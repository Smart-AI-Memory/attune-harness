"""Mechanical architecture ratchets for the v2.0 five-layer redesign.

These checks pin the current import-cycle size, deferred-import count, and
raw subprocess allowlist as strict upper bounds that may only shrink across
Milestones 1-3 (docs/specs/v2-architecture/).
"""

import ast
from pathlib import Path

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


def _internal_import_graph():
    py_files = sorted(PACKAGE.rglob("*.py"))
    imports = {}
    deferred = 0
    for path in py_files:
        rel = path.relative_to(PACKAGE)
        mod = ".".join(rel.with_suffix("").parts)
        if mod.endswith(".__init__"):
            mod = mod.removesuffix(".__init__")
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        targets = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                if node.module.startswith("attune_harness."):
                    targets.add(node.module.split(".")[1])
                elif node.level == 1:
                    targets.add(node.module.split(".")[0])
            elif isinstance(node, ast.ImportFrom) and node.level == 1 and node.module is None:
                for alias in node.names:
                    targets.add(alias.name)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for sub in ast.walk(node):
                    if isinstance(sub, ast.ImportFrom) and (
                        sub.level >= 1 or (sub.module and sub.module.startswith("attune_harness"))
                    ):
                        deferred += 1
        imports[mod] = targets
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


def test_raw_subprocess_calls_stay_within_allowlist():
    offenders = set()
    for path in sorted(PACKAGE.rglob("*.py")):
        rel = path.relative_to(PACKAGE).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if isinstance(node.func.value, ast.Name):
                    pair = (node.func.value.id, node.func.attr)
                    if pair in {("subprocess", "Popen"), ("subprocess", "run"), ("os", "killpg")}:
                        if rel not in RAW_PROCESS_ALLOWLIST:
                            offenders.add(f"{rel}:{node.lineno} {pair[0]}.{pair[1]}")
    assert not offenders, f"Unexpected raw process calls outside allowlist: {sorted(offenders)}"


def test_gui_build_module_is_absent():
    assert not (PACKAGE / "gui_build.py").exists()
