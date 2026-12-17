# Code in general
- Ensure code does not get out of sync with comments, docstrings, documentation.
- Make comments clear, concise and to the point.
- Write function doc strings except for trivial functions.
- Assume the reader is an expert in whatever language you are using.
- Separate computation from representation. E.g. one produce a typed result and then print it.
  Logic tests assert on results, format tests assert on rendering.
- Avoid replication of similar code: generalize and reuse functions.

# Make code/project as modern as possible within explicitly defined limits
- Strongly prefer to use patterns/features/syntax/modules/libraries of the project's
  *stated* lowest supported version of the programming language.
  - example for python: if pyproject.toml says python 3.9 needs to be supported, 3.9 is
    the version to target/optimize for, even if python 3.14 is installed.
  - if the project doesn't say that older language versions are supported, target/optimize
    for the latest version available.
- Same applies project management, meta-configuration, packaging, testing, etc.
  - example for python: use pyproject.toml (the new approach), instead of setup.py (the old approach)

# Testing
- Add unit tests for new or changed functionality.
- Run unit tests to check your work.
- Test corner cases.
