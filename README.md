# coding-agent-guides

Modular `AGENTS.md` instructions for LLM coding agents. Pick the snippets a
project needs from `instructions/` and build one `AGENTS.md` from them.

## Usage

```sh
./build-agents-md.py instructions/BASE.md instructions/CODE.md > /path/to/project/AGENTS.md
ln -s AGENTS.md /path/to/project/CLAUDE.md   # Claude Code reads CLAUDE.md
```

- The output inlines every snippet, so agents can't skip loading them. Each
  snippet is marked with its file name and a short SHA-256 of its content;
  compare with `sha256sum instructions/*.md` to see which are out of date.
- Don't edit the generated `AGENTS.md`. To update it, rerun the command.

## Conventions in the target project

- `AGENTS-THIS.md`: project-specific instructions, edited by humans. The
  generated `AGENTS.md` tells agents to read it and lets it take precedence.
  It's referenced at runtime (`@AGENTS-THIS.md` for Claude Code, plus a prose
  instruction for other agents), so edits need no rebuild.
- `AGENTS-FIELD-NOTES.md`: lessons learned, maintained by agents. Opt-in via
  the `FIELD-NOTES` snippet.

## Snippets

| File | Contents |
|---|---|
| `BASE` | Base: ask clarifying questions; flag contradictions, simplification and reuse opportunities; never push. Include it always. |
| `CLI-DESIGN` | Flag scope creep; dry-run mode for destructive operations. |
| `CLI-WRITING-STYLE` | Writing style for READMEs, `--help`, docstrings, comments and runtime messages. |
| `CODE` | Code readability, docstrings, modern language features; unit tests. |
| `DO-NO-EVIL` | Leave the host system alone: no package installs, config changes, `sudo` or privilege escalation. |
| `DOCUMENTATION-EXTRAS` | Keep a terms file, linked from the README. |
| `FIELD-NOTES` | Read and maintain `AGENTS-FIELD-NOTES.md`. |
| `GIT` | Record reasoning and design choices in commit messages. |
| `PROJECT-DISCOVERABILITY` | Keep the README and GitHub About/Topics search-engine friendly. |
| `PYTHON` | Run `ruff format` and `ruff check`. |

`AGENTS.md` (symlinked as `CLAUDE.md`) holds instructions for agents working
on this repo itself. Don't deploy it.

## License

MIT
