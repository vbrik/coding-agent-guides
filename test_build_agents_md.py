import asyncio

from build_agents_md import Bullet, Section, Selector, bullets, parse, render, wrap

DOC = """\
# A
Intro line.

- a1
- a2
  continued
  - sub
## A sub
- as1
# B
- b1
"""


def test_parse_tree() -> None:
    root = parse(DOC)
    a, b = root.children
    assert (a.title, a.level, b.title) == ("A", 1, "B")
    assert a.intro == ["Intro line."]
    _, a2, a_sub = a.children
    assert a2.text == "- a2\n  continued\n  - sub"
    assert isinstance(a_sub, Section) and a_sub.level == 2
    assert [x.text for x in bullets(root)] == ["- a1", a2.text, "- as1", "- b1"]


def test_render_keeps_only_selected() -> None:
    root = parse(DOC)
    _, a2, _, b1 = bullets(root)
    out = render(root, {a2, b1}, "x.md sha256:abc")
    assert "from: x.md sha256:abc" in out
    assert "- a1" not in out and "## A sub" not in out and "- as1" not in out
    order = ["# A\n", "Intro line.", "- a2\n  continued\n  - sub", "# B\n", "- b1"]
    positions = [out.index(s) for s in order]
    assert positions == sorted(positions)
    assert "\n\n\n" not in out


def test_render_nothing_selected_is_header_only() -> None:
    out = render(parse(DOC), set(), "x")
    assert "# A" not in out and "@AGENTS-THIS.md" in out


def test_ui_select_section_and_save() -> None:
    async def run() -> str | None:
        app = Selector(parse(DOC), "x")
        async with app.run_test() as pilot:
            await pilot.press("space")  # cursor starts on section A: selects all of A
            await pilot.press("ctrl+s")
        return app.return_value

    out = asyncio.run(run())
    assert out is not None
    assert all(s in out for s in ["- a1", "  - sub", "## A sub", "- as1"])
    assert "# B" not in out


def test_ui_shows_bullet_continuation_lines() -> None:
    async def run() -> tuple[list[str], set[Bullet]]:
        app = Selector(parse(DOC), "x")
        async with app.run_test() as pilot:
            tree = app.query_one("Tree")
            a2 = tree.root.children[0].children[1]
            labels = [str(a2.label)] + [str(c.label) for c in a2.children]
            tree.root.children[0].expand()
            await pilot.pause()
            tree.move_cursor(a2.children[1])  # the sub-bullet line
            await pilot.press("space")
            return labels, set(app.selected)

    labels, selected = asyncio.run(run())
    assert labels == ["[ ] - a2", "  continued", "  - sub"]
    assert [b.text for b in selected] == ["- a2\n  continued\n  - sub"]


def label_bg(tree, y: int, word: str):
    """Background colour of the segment of tree row y that shows word."""
    return next(seg.style.bgcolor for seg in tree.render_line(y) if word in seg.text)


def test_ui_cursor_skips_continuation_lines() -> None:
    # Lines with A expanded: 0 A, 1 a1, 2 a2, 3 continued, 4 sub, 5 A sub, 6 B
    async def run() -> tuple[list[int], bool, bool]:
        app = Selector(parse(DOC), "x")
        async with app.run_test() as pilot:
            tree = app.query_one("Tree")
            tree.root.children[0].expand()
            await pilot.pause()
            lines = []
            for key in ["down", "down", "down", "up"]:
                await pilot.press(key)
                lines.append(tree.cursor_line)
            tree.cursor_line = 3  # e.g. a mouse click on "continued"
            lines.append(tree.cursor_line)
            cursor_bg = label_bg(tree, 2, "a2")
            lit_on_a2 = label_bg(tree, 3, "continued") == cursor_bg
            await pilot.press("up")
            await pilot.pause()
            lit_on_a1 = label_bg(tree, 3, "continued") == cursor_bg
            return lines, lit_on_a2, lit_on_a1

    lines, lit_on_a2, lit_on_a1 = asyncio.run(run())
    assert lines == [1, 2, 5, 2, 2]
    assert lit_on_a2 and not lit_on_a1  # continuation lines share the bullet's highlight


def test_ui_right_expands_left_collapses_or_jumps_to_section() -> None:
    # Lines with A expanded: 0 A, 1 a1, 2 a2, 3 continued, 4 sub, 5 A sub, (6 as1), B
    async def run() -> tuple[list[tuple[str, int, bool, bool]], bool]:
        app = Selector(parse(DOC), "x")
        async with app.run_test() as pilot:
            tree = app.query_one("Tree")
            a = tree.root.children[0]
            a2, a_sub = a.children[1:]
            keys = "right right down down left down down down right down left left left left left"
            states = []
            for key in keys.split():
                await pilot.press(key)
                states.append((key, tree.cursor_line, a.is_expanded, a_sub.is_expanded))
            return states, a2.is_expanded

    states, a2_expanded = asyncio.run(run())
    assert states == [
        ("right", 0, True, False),  # expands A
        ("right", 0, True, False),  # already expanded
        ("down", 1, True, False),
        ("down", 2, True, False),
        ("left", 0, True, False),  # bullet a2: jumps to its section, A
        ("down", 1, True, False),
        ("down", 2, True, False),
        ("down", 5, True, False),
        ("right", 5, True, True),  # expands A sub
        ("down", 6, True, True),
        ("left", 5, True, True),  # bullet as1: jumps to A sub
        ("left", 5, True, False),  # collapses A sub
        ("left", 0, True, False),  # collapsed A sub: jumps to A
        ("left", 0, False, False),  # collapses A
        ("left", 0, False, False),  # collapsed top-level section: nowhere to go
    ]
    assert a2_expanded  # Left on a bullet never collapses its wrapped lines


def test_wrap_hangs_under_text_after_marker() -> None:
    text = "- one two three four five six\n  - seven eight nine ten\n  plain words here"
    assert wrap(text, 14) == [
        "- one two",
        "  three four",
        "  five six",
        "  - seven",
        "    eight nine",
        "    ten",
        "  plain words",
        "  here",
    ]


def test_ui_wraps_to_width_and_rewraps_on_resize() -> None:
    long_doc = "# " + "Title " * 20 + "\n- " + "word " * 40 + "\n"

    def rows(tree) -> list[str]:
        return [tree.render_line(y).text.rstrip() for y in range(tree.size.height)]

    async def run() -> tuple[list[str], list[str], int, int]:
        app = Selector(parse(long_doc), "x")
        async with app.run_test(size=(40, 20)) as pilot:
            tree = app.query_one("Tree")
            tree.root.expand_all()
            await pilot.pause()
            narrow = rows(tree)
            await pilot.press("right")
            scroll_x = tree.scroll_x
            await pilot.resize_terminal(80, 20)
            await pilot.pause()
            return narrow, rows(tree), scroll_x, tree.max_scroll_x

    narrow, wide, scroll_x, max_scroll_x = asyncio.run(run())
    assert scroll_x == max_scroll_x == 0
    title, *body = [r for r in narrow if r]
    assert title.endswith("…") and len(title) <= 40
    assert all(len(r) <= 40 for r in body) and len(body) > 4
    assert " ".join(body).split().count("word") == 40
    # no connector, and the wrapped text lines up with the text after "- "
    assert body[1] == " " * body[0].index("word") + body[1].lstrip()
    assert len([r for r in wide if r]) < len(narrow)


def test_ui_ctrl_c_quits_without_saving() -> None:
    async def run() -> tuple[bool, str | None]:
        app = Selector(parse(DOC), "x")
        async with app.run_test() as pilot:
            await pilot.press("space")  # something selected, so saving would output it
            await pilot.press("ctrl+c")
            await pilot.pause()
            return app.is_running, app.return_value

    assert asyncio.run(run()) == (False, None)


def test_ui_toggle_twice_clears() -> None:
    async def run() -> set[Bullet]:
        app = Selector(parse(DOC), "x")
        async with app.run_test() as pilot:
            await pilot.press("space", "space")
            return set(app.selected)

    assert asyncio.run(run()) == set()
