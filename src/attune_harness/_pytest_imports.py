"""Observe cached imports for the standalone pytest worker."""

import builtins
from functools import partial
import importlib
from importlib.util import resolve_name
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
import threading
from types import FunctionType, MethodType, ModuleType


class ImportObserver:
    """Separate the worker and pytest defaults from project and plugin imports."""

    def __init__(self, root, options):
        self.root = root
        self.prefix = os.path.normcase(str(root) + os.sep)
        self.main_thread = threading.current_thread()
        self._lock = threading.Lock()
        self.roots = set()
        self.seen_paths = set()
        self.startup_paths = set()
        self.external_roots = set()
        self.project_files = {}
        self.startup = {}
        self.requested = set()
        self.plugins = set()
        self.callbacks = set()
        self.loading = {}
        for flag, value in zip(options, options[1:]):
            if flag == "-p" and not value.startswith("no:"):
                self.plugins.add(value)
                self.requested.update(self.imports(value, sys.modules.get(value)))

    def pytest_addoption(self, parser):
        # Replayed at programmatic registration, after pytest loads its actual
        # defaults but before it processes project addopts, -p and conftests.
        with self._lock:
            self.startup.update(sys.modules)
            self.startup_paths.update(
                os.path.normcase(os.path.abspath(entry))
                for entry in sys.path if isinstance(entry, str)
            )

    def pytest_plugin_registered(self, plugin, manager):
        if isinstance(plugin, ModuleType) and not plugin.__name__.startswith("_pytest."):
            self.plugins.add(plugin.__name__)
            self.activate(plugin.__name__)
        # A plugin can re-export hook implementations from installed helpers.
        if plugin is not self:
            for hook in manager.get_hookcallers(plugin) or ():
                for impl in hook.get_hookimpls():
                    if impl.plugin is plugin:
                        self.callback(impl.function)

    def pytest_fixture_setup(self, fixturedef):
        self.callback(fixturedef.func)

    def callback(self, func):
        # Pytest may invoke a re-exported object with no plugin frame on
        # the stack. Keep both the wrapper and the wrapped implementation.
        from inspect import getattr_static

        pending = [func]
        seen = set()
        while pending:
            current = pending.pop()
            if current is None or id(current) in seen:
                continue
            seen.add(id(current))
            pending.append(getattr_static(current, "__wrapped__", None))
            if isinstance(current, partial):
                pending.append(current.func)
            elif isinstance(current, (MethodType, staticmethod, classmethod)):
                pending.append(current.__func__)
            elif isinstance(current, FunctionType):
                name = current.__module__
                if name and not name.startswith("_pytest."):
                    self.callbacks.add(current.__code__)
                    self.activate(name)
            else:
                pending.append(getattr_static(type(current), "__call__", None))

    def activate(self, module):
        # Pytest can discover a plugin only after its module body has run.
        with self._lock:
            self.requested.update(self.imports(module, sys.modules.get(module)))
            self.requested.update(self.loading.pop(module, ()))

    def pytest_load_initial_conftests(self, early_config):
        import pytest

        for entry in early_config.getini("pythonpath"):
            path = Path(entry).resolve()
            with self._lock:
                self.roots.add(path)
            if not path.is_relative_to(self.root):
                raise pytest.UsageError("Configured pythonpath outside captured inputs")

    def pytest_sessionfinish(self, session):
        self.observe_roots()

    def observe_roots(self):
        # A test can restore sys.path before teardown. Retain paths at import
        # time, resolving relative entries against the then-current directory.
        entries = list(sys.path)
        with self._lock:
            for entry in entries:
                if not isinstance(entry, str) or entry in self.seen_paths:
                    continue
                if os.path.isabs(entry):
                    self.seen_paths.add(entry)
                abs_entry = os.path.abspath(entry)
                path = Path(abs_entry)
                if path.is_relative_to(self.root):
                    self.roots.add(path)
                elif self.startup_paths and os.path.normcase(abs_entry) not in self.startup_paths:
                    self.external_roots.add(path.resolve())

    def _caller_context(self, frame):
        # Worker threads (for example ThreadPoolExecutor) drop the captured
        # caller frame; fail closed by attributing non-main-thread imports.
        if threading.current_thread() is not self.main_thread:
            return True, set()
        pending = set()
        while frame is not None:
            module = frame.f_globals.get("__name__")
            if module in self.plugins or frame.f_code in self.callbacks:
                return True, pending
            # Only third-party plugin bodies need delayed attribution.
            # Pytest registers the observer before loading configured plugins.
            if (
                self.startup and frame.f_code.co_name == "<module>"
                and isinstance(module, str) and module != "__main__"
                and not module.startswith("_pytest.")
            ):
                pending.add(module)
            filename = frame.f_code.co_filename
            if filename.startswith("<"):
                filename = frame.f_globals.get("__file__")
            if isinstance(filename, str) and filename and not filename.startswith("<"):
                # runpy can preserve a filename relative to the execution cwd.
                path = os.path.abspath(filename) if not os.path.isabs(filename) else filename
                in_project = self.project_files.get(path)
                if in_project is None:
                    in_project = os.path.normcase(os.path.normpath(path)).startswith(self.prefix)
                    self.project_files[path] = in_project
                if in_project:
                    return True, pending
            frame = frame.f_back
        return False, pending

    def _record_origins(self, attributed, pending, origins):
        if not origins:
            return
        with self._lock:
            if attributed:
                self.requested.update(origins)
            for candidate in pending:
                self.loading.setdefault(candidate, set()).update(origins)

    def attribute(self, frame, name, imported, fromlist=()):
        # Helpers and dynamic code may have no captured filename of their own.
        attributed, pending = self._caller_context(frame)
        if not attributed and not pending:
            return
        self._record_origins(attributed, pending, self.imports(name, imported, fromlist))

    def attribute_failed(self, frame, exc, name, fromlist=()):
        """Retain origins executed before a failed import was evicted from sys.modules."""
        attributed, pending = self._caller_context(frame)
        if not attributed and not pending:
            return
        origins = set(self.imports(name, None, fromlist)) if name else set()
        observer_file = Path(__file__).resolve()
        tb = exc.__traceback__
        while tb is not None:
            f_globals = tb.tb_frame.f_globals
            mod_name = f_globals.get("__name__")
            mod_file = f_globals.get("__file__")
            if (
                isinstance(mod_name, str) and mod_name
                and not mod_name.startswith(("_pytest.", "importlib", "_frozen_importlib"))
                and isinstance(mod_file, str) and mod_file and not mod_file.startswith("<")
            ):
                resolved = Path(mod_file).resolve()
                if resolved != observer_file:
                    origins.add((mod_name, resolved))
                    origins.update(self.imports(mod_name, None))
            tb = tb.tb_next
        filename = getattr(exc, "filename", None)
        if name and isinstance(filename, str) and filename and not filename.startswith("<"):
            origins.add((name, Path(filename).resolve()))
        self._record_origins(attributed, pending, origins)

    @staticmethod
    def imports(name, module, fromlist=()):
        """Freeze paths before a caller can remove or replace the imported objects."""
        modules = [(name, sys.modules.get(name))]
        if isinstance(module, ModuleType):
            # A dotted __import__ may return a parent. A from-list can also
            # return a module still exported after removal from sys.modules.
            if modules[0][1] is not module or name != module.__name__:
                modules.append((module.__name__, module))
            if isinstance(fromlist, (tuple, list)):
                modules.extend(ImportObserver.exports(name, module, fromlist))

        origins = set()
        for key, value in modules:
            while key:
                path = vars(value).get("__file__") if isinstance(value, ModuleType) else None
                if isinstance(path, str):
                    origins.add((key, Path(path).resolve()))
                key = key.rpartition(".")[0]
                value = sys.modules.get(key)
        return origins

    @staticmethod
    def exports(name, module, fromlist):
        namespace = vars(module)
        for item in fromlist:
            if item == "*":
                exports = namespace.get("__all__")
                if not isinstance(exports, (list, tuple)):
                    exports = [k for k in namespace if isinstance(k, str) and not k.startswith("_")]
            else:
                exports = (item,)
            for key in exports:
                if not isinstance(key, str):
                    continue
                value = namespace.get(key)
                if isinstance(value, ModuleType):
                    yield value.__name__, value
                elif item != "*":
                    child = f"{name}.{key}"
                    yield child, sys.modules.get(child)

    def run(self, worker):
        """Watch both import entry points, including hits in sys.modules."""
        original = builtins.__import__
        library = importlib.__import__
        import_module = importlib.import_module

        def traced(load):
            def observe(name, globals=None, locals=None, fromlist=(), level=0):
                # A captured module may run while pytest itself is importing.
                self.observe_roots()
                try:
                    module = load(name, globals, locals, fromlist, level)
                except BaseException as exc:
                    caller = sys._getframe(1)
                    target = name
                    if level:
                        package = globals.get("__package__") if isinstance(globals, dict) else None
                        try:
                            target = resolve_name("." * level + name, package)
                        except (TypeError, ValueError):
                            target = name
                    self.attribute_failed(caller, exc, target, fromlist)
                    raise
                caller = sys._getframe(1)
                if name == "pytest" and caller.f_code is worker.__code__:
                    # Keep the worker's import order and add our plugin only to
                    # its call. Restore pytest.main before project code runs.
                    main = module.main

                    def with_observer(args, plugins):
                        module.main = main
                        return main(args, plugins=[*plugins, self])

                    module.main = with_observer
                # Assertion rewriting injects this before the test's own imports.
                if (
                    name == "_pytest.assertion.rewrite"
                    and caller.f_globals.get("@py_builtins") is builtins
                    and "@pytest_ar" not in caller.f_globals
                ):
                    return module
                absolute = module.__name__ if level else name
                if level and not fromlist and "." in name:
                    # Both __import__ APIs return the first requested component
                    # for a dotted relative import with an empty from-list.
                    absolute += "." + name.partition(".")[2]
                self.attribute(caller, absolute, module, fromlist)
                return module

            return observe

        def dynamic(name, package=None):
            self.observe_roots()
            try:
                module = import_module(name, package)
            except BaseException as exc:
                try:
                    target = resolve_name(name, package)
                except (TypeError, ValueError):
                    target = name
                self.attribute_failed(sys._getframe(1), exc, target)
                raise
            self.attribute(sys._getframe(1), resolve_name(name, package), module)
            return module

        builtins.__import__ = traced(original)
        importlib.__import__ = traced(library)
        importlib.import_module = dynamic
        try:
            return worker()
        finally:
            builtins.__import__ = original
            importlib.__import__ = library
            importlib.import_module = import_module

    def annotate(self, data):
        with self._lock:
            roots = set(self.roots)
            external_roots = set(self.external_roots)
            requested = set(self.requested)
            startup = dict(self.startup)
        data["import_roots"] = sorted(
            (path.relative_to(self.root) if path.is_relative_to(self.root) else path).as_posix()
            for path in roots if path != self.root
        )
        data["external_roots"] = sorted(str(path) for path in external_roots)
        # The original worker reports the final cache. Retain only the
        # additional paths that would otherwise be lost during teardown.
        earlier = {}
        for name, path in sorted(requested):
            if name not in data["module_origins"] or Path(data["module_origins"][name]) != path:
                earlier.setdefault(name, []).append(str(path))
        data["earlier_origins"] = earlier
        data["startup_only"] = sorted(
            name for name, origin in data["module_origins"].items()
            if name in startup and (name, Path(origin)) not in requested
            and sys.modules.get(name) is startup[name]
            and not Path(origin).is_relative_to(self.root)
        )


def main():
    # The original worker and its hash remain usable for existing requests.
    # Only new requests bind this launcher and require the extra observations.
    sys.argv.pop(0)
    worker = runpy.run_path(sys.argv[0])["main"]
    observer = ImportObserver(Path(sys.argv[1]).resolve(), sys.argv[6:])
    output = Path(sys.argv[2])
    with tempfile.TemporaryDirectory(dir=output.parent) as staging:
        report = Path(staging) / "worker.json"
        sys.argv[2] = str(report)
        code = observer.run(worker)
        if code == 0 and (not observer.startup or not observer.roots):
            raise ValueError("Missing pytest import observer")
        data = json.loads(report.read_bytes())
        observer.annotate(data)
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
