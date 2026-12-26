"""Observe cached imports for the standalone pytest worker. PYTEST_DONT_REWRITE"""

import builtins
import importlib
from importlib.util import resolve_name
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile


# The worker loads this launcher as its first explicit pytest plugin. Snapshot
# before project conftests and collection, not after fixtures have imported code.
_startup = {}
_roots = set()


def pytest_load_initial_conftests(early_config):
    _startup.update(sys.modules)
    _roots.update(early_config.getini("pythonpath"))


def pytest_sessionfinish(session):
    # Pytest also adds non-package test directories to the import path.
    _roots.update(Path(os.path.abspath(p)) for p in sys.path if isinstance(p, str) and p)


def _run(worker, root, requested):
    """Notice imports from captured code even when Python hits sys.modules."""
    original = builtins.__import__
    import_module = importlib.import_module
    prefix = os.path.normcase(str(root) + os.sep)

    def captured(frame):
        # importorskip forwards a project request through pytest's own frame.
        if (
            frame.f_globals.get("__name__") == "_pytest.outcomes"
            and frame.f_code.co_name == "importorskip"
            and frame.f_back is not None
        ):
            frame = frame.f_back
        filename = frame.f_code.co_filename
        if filename.startswith("<"):
            filename = frame.f_globals.get("__file__")
        return isinstance(filename, str) and os.path.normcase(filename).startswith(prefix)

    def record(name):
        while name:
            requested.add(name)
            name = name.rpartition(".")[0]

    def observe(name, globals=None, locals=None, fromlist=(), level=0):
        module = original(name, globals, locals, fromlist, level)
        caller = sys._getframe(1)
        if captured(caller):
            # Pytest injects this import before the test's own statements.
            if (
                name == "_pytest.assertion.rewrite"
                and caller.f_globals.get("@py_builtins") is builtins
                and "@pytest_ar" not in caller.f_globals
            ):
                return module
            absolute = module.__name__ if level else name
            record(absolute)
            if isinstance(fromlist, (tuple, list)):
                for item in fromlist:
                    if isinstance(item, str):
                        record(f"{absolute}.{item}")
        return module

    def dynamic(name, package=None):
        module = import_module(name, package)
        if captured(sys._getframe(1)):
            record(resolve_name(name, package))
        return module

    builtins.__import__ = observe
    importlib.import_module = dynamic
    try:
        return worker()
    finally:
        builtins.__import__ = original
        importlib.import_module = import_module


def main():
    # The original worker and its hash remain usable for existing requests.
    # Only new requests bind this launcher and require the extra observations.
    sys.argv.pop(0)
    worker = runpy.run_path(sys.argv[0])["main"]
    root = Path(sys.argv[1]).resolve()
    output = Path(sys.argv[2])
    # Insert before all user plugins, after the worker's five positional arguments.
    sys.argv[6:6] = ["-p", "__main__"]
    requested = set()
    with tempfile.TemporaryDirectory(dir=output.parent) as staging:
        report = Path(staging) / "worker.json"
        sys.argv[2] = str(report)
        code = _run(worker, root, requested)
        data = json.loads(report.read_bytes())
        data["import_roots"] = sorted({
            path.relative_to(root).as_posix()
            for entry in _roots
            if (path := Path(os.path.normpath(entry))).is_relative_to(root) and path != root
        })
        data["startup_only"] = sorted(
            name for name in data["module_origins"]
            if name in _startup and name not in requested
            and sys.modules.get(name) is _startup[name]
            and not Path(data["module_origins"][name]).is_relative_to(root)
        )
        if not _startup and code == 0:
            raise ValueError("Missing pytest import observer")
        # Publish the complete report once, never replacing an existing artifact.
        complete = Path(staging) / "pytest.json"
        with complete.open("x", encoding="utf-8") as stream:
            json.dump(data, stream, ensure_ascii=False, allow_nan=False)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(complete, output)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
