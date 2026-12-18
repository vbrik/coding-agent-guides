import asyncio

from build_agents_md import Bullet, Section, Selector, bullets, parse, render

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
    assert labels == ["[ ] - a2", "    continued", "    - sub"]
    assert [b.text for b in selected] == ["- a2\n  continued\n  - sub"]


def test_ui_footer_advertises_horizontal_scroll() -> None:
    long_doc = "# A\n- " + "word " * 40 + "\n"

    async def run() -> tuple[set[str], int]:
        app = Selector(parse(long_doc), "x")
        async with app.run_test(size=(40, 10)) as pilot:
            tree = app.query_one("Tree")
            tree.root.expand_all()
            await pilot.pause()
            shown = {
                b.action for _, b, _, _ in app.screen.active_bindings.values() if b.show
            }
            await pilot.press("right")
            await pilot.pause()
            return shown, tree.scroll_x

    shown, scroll_x = asyncio.run(run())
    assert {"scroll_left", "scroll_right"} <= shown
    assert scroll_x > 0


def test_ui_marks_rows_cut_off_at_right_edge() -> None:
    long_doc = "# A\n- " + "word " * 40 + "\n- short\n"

    async def run() -> tuple[list[str], list[str]]:
        app = Selector(parse(long_doc), "x")
        async with app.run_test(size=(40, 10)) as pilot:
            tree = app.query_one("Tree")
            tree.root.expand_all()
            await pilot.pause()
            before = [tree.render_line(y).text for y in range(3)]
            tree.scroll_to(x=tree.max_scroll_x, animate=False)
            await pilot.pause()
            after = [tree.render_line(y).text for y in range(3)]
            return before, after

    (section, long, short), after = asyncio.run(run())
    assert long.endswith("->") and "word" in long
    assert not section.rstrip().endswith("->") and not short.rstrip().endswith("->")
    assert not any(row.rstrip().endswith("->") for row in after)  # scrolled to the end


def test_ui_toggle_twice_clears() -> None:
    async def run() -> set[Bullet]:
        app = Selector(parse(DOC), "x")
        async with app.run_test() as pilot:
            await pilot.press("space", "space")
            return set(app.selected)

    assert asyncio.run(run()) == set()
