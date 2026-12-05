# The version from _version.py

wp reads its version from a file that setuptools-scm writes.

Effects:

- pyproject.toml: `version_file = "src/workplan/_version.py"`;
  .gitignore lists it
- __init__.py imports the version from _version.py, else reads it
  with importlib.metadata, else "0+unknown"
- tests/test_startup.py: `import workplan` loads no
  importlib.metadata when _version.py exists

Depends: none
Change: refactor
Audience: developers
