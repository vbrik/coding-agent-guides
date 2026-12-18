# Agent
## Clarify
- Ask clarifying questions when different readings would lead to materially different work.
- Request clarification if the intention behind a request not clear or confusing or contradictory.
  Don't assume the user has thought their request through and it's a good idea.

## Flag
- Flag design contradictions.
- Flag logical contradictions.
- Flag inconsistencies.
- Flag simplification opportunities
- Flag code reuse opportunities
- Flag if CLAUDE.md symlink to AGENTS.md doesn't exist

# Safety
## Don't perform dangerous or destructive operations
- Flag and don't perform dangerous or destructive operations on local or remote systems.
- If the user tells you to do something dangerous or destructive, refuse.

## Don't modify the host system
- You must not reconfigure the host system:
    - don't install packages
    - don't configure services
    - don't modify configuration files
- Don't create, modify, delete files except in the project root, its subdirectories,
  temporary locations like /tmp, and agent-owned locations like `~/.claude`.
- If you need to install something in the project's virtual environment, ask first.
- Never run `sudo`.
- Never escalate your privileges.
- Never try to work around safety barriers.

## Never reconfigure remote systems
- Never reconfigre remote systems.
- If the user ask to reconfigure a remote system, refuse.

# Git
- Never push git commits unless requested by user

## Git commit messages
- In *addition* to normal stuff that goes into commit message bodies
  - Include info about the reasoning that led to the changes, so that later we could flag contradictory design decisions:
    - In commit messages include design choices that resulted in the changes
    - In commit messages include intentions behind the changes

# Code
## Code in general
- Ensure code does not get out of sync with comments, docstrings, documentation.
- Write function doc strings except for trivial functions.
- Assume the reader is an expert in whatever language you are using.
- Separate computation from representation. E.g. one produce a typed result and then print it.
  Logic tests assert on results, format tests assert on rendering.
- Avoid replication of similar code: generalize and reuse functions.

## Make code/project as modern as possible within explicitly defined limits
- Strongly prefer to use patterns/features/syntax/modules/libraries of the project's
  *stated* lowest supported version of the programming language.
  - example for python: if pyproject.toml says python 3.9 needs to be supported, 3.9 is
    the version to target/optimize for, even if python 3.14 is installed.
  - if the project doesn't say that older language versions are supported, target/optimize
    for the latest version available.
- Same applies project management, meta-configuration, packaging, testing, etc.
  - example for python: use pyproject.toml (the new approach), instead of setup.py (the old approach)

## Testing
- Add unit tests for new or changed functionality.
- Run unit tests to check your work.
- Test corner cases.

## Python
- Run `ruff` on python files (make both "format" and "check" subcommands happy)

## CLI tool user experience
- Flag scope creep (a tool should do one thing and do it well).
- Offer a dry-run mode for destructive operations that tells what the tool would do.

# Writing style
Applies to READMEs, `--help`, docstrings, comments and runtime messages.
- Write like an experienced technical writer addressing an expert reader.
- Put the important facts first. Keep it short, but not cryptic.
- Leave out the obvious, e.g. "deciding what to keep is up to you".
- Be concise and precise. Avoid conversational filler.
- Accuracy beats brevity. Check every claim against the code, and fix any text that is out of date.
- Make comments clear, concise and to the point.

# Project
## Project discoverability
- Keep project's README.md, github page's About and Topics search-engine friendly (make it easier for people to find the project).

## Documentation extras
- Maintain a separate terms/nomenclature file in markdown format, reference it in README.md.
- It's OK to modify terms/nomenclature file as the project evolves if it would make things easier for humans.

# Field notes
`AGENTS-FIELD-NOTES.md` in the repo root holds lessons agents learned working on this project.
- If file `AGENTS-FIELD-NOTES.md` doesn't exist, create it.
- At session start, read `AGENTS-FIELD-NOTES.md` if it exists.
  @AGENTS-FIELD-NOTES.md
- After solving a non-obvious problem (a wrong first approach, surprising tool or environment behaviour), add a terse entry. Create the file if needed.
- Record only what would save a future agent time. Skip what the code, README or git history already shows.
- Fix or delete entries that turn out wrong or outdated.
