"""Mechanical architecture ratchets for the v2.0 five-layer redesign.

These checks pin the current import-cycle size, deferred-import count, and
raw subprocess allowlist as strict upper bounds that may only shrink across
Milestones 1-3 (docs/specs/v2-architecture/).
"""

import ast
from collections import ChainMap
from importlib.util import resolve_name
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "src" / "attune_harness"

# High-water marks at M1.1 baseline; lower these numbers as Milestones 1-3 progress.
MAX_LARGEST_SCC = 47
MAX_CYCLIC_MODULES = 58
MAX_DEFERRED_INTERNAL_IMPORTS = 484

# Modules currently permitted to call subprocess.Popen / subprocess.run / os.killpg
# directly. Milestone 2 (M2.1) routes plan_oauth and plan_keychain through kernel/process.py.
RAW_PROCESS_ALLOWLIST = frozenset({
    "process.py",
    "windows.py",
    "_windows_worker.py",
    "plan_oauth.py",
    "plan_keychain.py",
    "test_scope.py",
    "voyage_sources.py",
})


def _internal_import_graph(package=PACKAGE):
    modules = {}
    for path in sorted(package.rglob("*.py")):
        parts = path.relative_to(package).with_suffix("").parts
        if parts[-1] == "__init__":
            parts = parts[:-1]
        modules[".".join(("attune_harness", *parts))] = path

    imports = {}
    deferred = 0
    for mod, path in modules.items():
        parent = mod if path.name == "__init__.py" else mod.rpartition(".")[0]
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        targets = set()
        internal = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = {alias.name for alias in node.names}
            elif isinstance(node, ast.ImportFrom):
                base = resolve_name("." * node.level + (node.module or ""), parent)
                names = {base, *(f"{base}.{alias.name}" for alias in node.names)}
            else:
                continue
            linked = names.intersection(modules)
            if linked:
                internal.add(node)
                targets.update(name.removeprefix("attune_harness.") for name in linked)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                deferred += sum(sub in internal for sub in ast.walk(node))
        imports[mod.removeprefix("attune_harness.")] = targets
    return imports, deferred


def _strongly_connected_components(graph):
    visited_idx = {}
    low = {}
    stack = []
    on_stack = set()
    sccs = []
    counter = 0

    def strongconnect(node):
        nonlocal counter
        visited_idx[node] = low[node] = counter
        counter += 1
        stack.append(node)
        on_stack.add(node)
        for neighbor in graph.get(node, ()):
            if neighbor not in graph:
                continue
            if neighbor not in visited_idx:
                strongconnect(neighbor)
                low[node] = min(low[node], low[neighbor])
            elif neighbor in on_stack:
                low[node] = min(low[node], visited_idx[neighbor])
        if low[node] == visited_idx[node]:
            component = []
            while True:
                member = stack.pop()
                on_stack.remove(member)
                component.append(member)
                if member == node:
                    break
            if len(component) > 1:
                sccs.append(sorted(component))

    for vertex in graph:
        if vertex not in visited_idx:
            strongconnect(vertex)
    return sccs


def test_import_cycles_and_deferred_imports_do_not_grow():
    graph, deferred = _internal_import_graph()
    sccs = _strongly_connected_components(graph)
    largest = max((len(component) for component in sccs), default=0)
    total_cyclic = sum(len(component) for component in sccs)
    assert largest <= MAX_LARGEST_SCC, (
        f"Largest import cycle grew to {largest} (max {MAX_LARGEST_SCC}): {sccs}"
    )
    assert total_cyclic <= MAX_CYCLIC_MODULES, (
        f"Total cyclic modules grew to {total_cyclic} (max {MAX_CYCLIC_MODULES}): {sccs}"
    )
    assert deferred <= MAX_DEFERRED_INTERNAL_IMPORTS, (
        f"Deferred internal imports grew to {deferred} (max {MAX_DEFERRED_INTERNAL_IMPORTS})"
    )


def _raw_process_calls(tree):
    calls = []
    declarations = []

    def collect(node, names, closure):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.maps[0].setdefault(node.name, set())
            local = closure.new_child()
            if not isinstance(node, ast.ClassDef):
                for arg in ast.iter_child_nodes(node.args):
                    if isinstance(arg, ast.arg):
                        local[arg.arg] = set()
            # Methods close over enclosing functions, skipping class attributes.
            inner = closure if isinstance(node, ast.ClassDef) else local
            for child in ast.iter_child_nodes(node):
                if isinstance(child, ast.stmt):
                    collect(child, local, inner)
                else:  # Decorators, defaults and bases use the surrounding scope.
                    collect(child, names, closure)
            return
        scope = names.maps[0]
        if isinstance(node, (ast.Global, ast.Nonlocal)):
            declarations.append((node, names))
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            scope.setdefault(node.id, set())
        elif isinstance(node, ast.Import):
            for alias in node.names:
                targets = scope.setdefault(alias.asname or alias.name.split(".")[0], set())
                if alias.name in ("os", "subprocess"):
                    targets.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                targets = scope.setdefault(alias.asname or alias.name, set())
                if not node.level and node.module in ("os", "subprocess"):
                    targets.add(f"{node.module}.{alias.name}")
        elif isinstance(node, ast.Call):
            calls.append((node, names))
        for child in ast.iter_child_nodes(node):
            collect(child, names, closure)

    # Resolve after collection so a function can use imports below its definition.
    module = ChainMap({"subprocess": {"subprocess"}, "os": {"os"}})
    collect(tree, module, module)
    # Link each declaration to its owner, including assignments below a nested def.
    for node, names in declarations:
        for name in node.names:
            if isinstance(node, ast.Global):
                owner = module.maps[0].setdefault(name, set())
            else:
                enclosing = names.maps[1:-1]
                owner = next((scope[name] for scope in enclosing if name in scope), None)
                if owner is None:
                    # For unrecognized bindings, check all possible function owners.
                    for scope in enclosing:
                        scope.setdefault(name, set()).update(names.maps[0].get(name, ()))
                    continue
            owner.update(names.maps[0].get(name, ()))
            names[name] = owner

    def possible_targets(names, key):
        # Empty binding markers must not hide a possible imported default argument.
        return next((scope[key] for scope in names.maps if scope.get(key)), set())

    for node, names in calls:
        func = node.func
        if isinstance(func, ast.Name):
            targets = possible_targets(names, func.id)
        elif isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
            targets = {f"{name}.{func.attr}" for name in possible_targets(names, func.value.id)}
        else:
            continue
        for target in sorted(targets & {"subprocess.Popen", "subprocess.run", "os.killpg"}):
            yield node.lineno, target


def test_raw_subprocess_calls_stay_within_allowlist():
    offenders = set()
    for path in sorted(PACKAGE.rglob("*.py")):
        rel = path.relative_to(PACKAGE).as_posix()
        if rel not in RAW_PROCESS_ALLOWLIST:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for line, target in _raw_process_calls(tree):
                offenders.add(f"{rel}:{line} {target}")
    assert not offenders, f"Unexpected raw process calls outside allowlist: {sorted(offenders)}"


def test_gui_build_module_is_absent():
    assert not (PACKAGE / "gui_build.py").exists()


@pytest.mark.parametrize("left,right", [
    ("from .b import value", "from . import a"),
    ("from ..kernel.b import value", "from attune_harness.kernel import a"),
    ("import attune_harness.kernel.b as b", "import attune_harness.kernel.a"),
])
def test_nested_imports_form_cycle(tmp_path, left, right):
    kernel = tmp_path / "kernel"
    kernel.mkdir()
    (kernel / "a.py").write_text(f"def load():\n    {left}\n", encoding="utf-8")
    (kernel / "b.py").write_text(right + "\n", encoding="utf-8")
    graph, deferred = _internal_import_graph(tmp_path)
    assert _strongly_connected_components(graph) == [["kernel.a", "kernel.b"]]
    assert deferred == 1


@pytest.mark.parametrize("source,target", [
    ("from subprocess import run\nrun([])", "subprocess.run"),
    ("from subprocess import Popen as launch\nlaunch([])", "subprocess.Popen"),
    ("import subprocess as proc\nproc.run([])", "subprocess.run"),
    ("from os import killpg as stop\nstop(1, 2)", "os.killpg"),
])
def test_raw_process_import_aliases(source, target):
    assert list(_raw_process_calls(ast.parse(source))) == [(2, target)]


def test_unrelated_local_import_cannot_hide_process_call():
    tree = ast.parse("""import subprocess

def launch():
    subprocess.run(["echo", "ok"])

def unrelated():
    import os as subprocess
    return subprocess.getcwd()
""")
    assert list(_raw_process_calls(tree)) == [(4, "subprocess.run")]


def test_process_aliases_follow_enclosing_functions_and_skip_class_locals():
    tree = ast.parse("""def outer():
    class Worker:
        import os as proc

        async def launch(self):
            proc.Popen([])

    import subprocess as proc

def unrelated(proc):
    proc.Popen([])
""")
    assert list(_raw_process_calls(tree)) == [(6, "subprocess.Popen")]


def test_global_import_reaches_module_calls():
    tree = ast.parse("""def setup():
    global proc
    import subprocess as proc

setup()
proc.run(["echo", "ok"])
""")
    assert list(_raw_process_calls(tree)) == [(6, "subprocess.run")]


def test_nonlocal_import_reaches_only_its_enclosing_scope():
    tree = ast.parse("""def outer():
    def setup():
        def load():
            nonlocal start
            from subprocess import Popen as start
        load()
    start = None
    setup()
    start([])

def unrelated(start):
    start([])
""")
    assert list(_raw_process_calls(tree)) == [(9, "subprocess.Popen")]


def test_later_import_cannot_hide_earlier_call():
    tree = ast.parse("""import subprocess as proc
proc.run([])
import os as proc
proc.killpg(1, 2)
""")
    assert list(_raw_process_calls(tree)) == [(2, "subprocess.run"), (4, "os.killpg")]


def test_default_parameter_keeps_possible_imported_target():
    tree = ast.parse("""import subprocess as proc
def run(proc=proc):
    proc.run([])
""")
    assert list(_raw_process_calls(tree)) == [(3, "subprocess.run")]
