# coding-agent-guides

Modular `AGENTS.md` instructions for LLM coding agents. Pick the sections and
bullets a project needs from `instructions.md` in a terminal UI; the tool
prints the resulting `AGENTS.md`.

## Usage

```sh
./build_agents_md.py > /path/to/project/AGENTS.md   # needs uv; installs textual itself
ln -s AGENTS.md /path/to/project/CLAUDE.md         # Claude Code reads CLAUDE.md
```

Keys: Up/Down move, Right expands a section, Left collapses it (or, on a
bullet or collapsed section, jumps to the enclosing section), Enter toggles
a section, Space selects a bullet (with its sub-bullets) or a whole
section, Ctrl+S prints the result, Q, Esc or Ctrl+C quits with no output
(exit 1). Long bullets wrap to the terminal's width; the cursor moves by
whole bullets. A section's non-bullet text shows under its heading without a
checkbox; the output includes it whenever a bullet of the section is selected.
The UI draws on stderr, so redirecting stdout is safe.

- The output inlines every selected bullet, so agents can't skip loading
  them.
- Its first line records a short SHA-256 of `instructions.md`; compare with
  `sha256sum instructions.md` to see whether the project is out of date.
- Don't edit the generated `AGENTS.md`. To update it, rerun the tool.

## Conventions in the target project

- `AGENTS-THIS.md`: project-specific instructions, edited by humans. The
  generated `AGENTS.md` tells agents to read it and lets it take precedence.
  It's referenced at runtime (`@AGENTS-THIS.md` for Claude Code, plus a prose
  instruction for other agents), so edits need no rebuild.
- `AGENTS-FIELD-NOTES.md`: lessons learned, maintained by agents. Opt-in via
  the "Field notes" section.

## Areas of `instructions.md`

| Section | Contents |
|---|---|
| Agent | Ask clarifying questions; flag contradictions, simplification and reuse opportunities. |
| Safety | No dangerous operations; leave the host and remote systems alone: no installs, config changes, `sudo`. |
| Git | Never push unasked; record reasoning and design choices in commit messages. |
| Code | Readability, docstrings, modern language features within stated limits; testing; Python; CLI tools. |
| Writing style | READMEs, `--help`, docstrings, comments and runtime messages. |
| Project | Discoverability; terms file linked from the README. |
| Field notes | Read and maintain `AGENTS-FIELD-NOTES.md`. |

Tests: `uv run --with textual --with pytest pytest -q`.

`AGENTS.md` (symlinked as `CLAUDE.md`) holds instructions for agents working
on this repo itself. Don't deploy it.

## License

MIT
