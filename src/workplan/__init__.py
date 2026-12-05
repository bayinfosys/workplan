"""workplan: plan and record development work in git."""

# setuptools-scm writes _version.py when the package is built or
# installed. importlib.metadata costs a command about 45 ms to start, so
# it is read only from a source tree that was never installed.
try:
    from workplan._version import version as __version__
except ImportError:
    from importlib.metadata import PackageNotFoundError, version

    try:
        __version__ = version("workplan")
    except PackageNotFoundError:
        __version__ = "0+unknown"
