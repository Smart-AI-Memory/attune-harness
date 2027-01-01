"""Report advisory source and Ruff metrics for one committed Harness revision."""

import argparse
import ast
from collections import Counter
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile
import tomllib

PACKAGE = "src/attune_harness"
CONFIG = "pyproject.toml"
RULES = "C90,F,B,SIM,TID,PLC0415"


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root)


def tracked_inputs(root, commit):
    """Accept only regular sources and one self-contained Ruff configuration."""
    entries = git(
        root, "ls-tree", "-rz", commit, "--", CONFIG, "ruff.toml", ".ruff.toml", "src"
    )
    blobs = {}
    for entry in entries.decode().split("\0"):
        if not entry:
            continue
        metadata, name = entry.split("\t", 1)
        mode, kind, oid = metadata.split()
        in_package = name.startswith(PACKAGE + "/")
        path = Path(name)
        if name != CONFIG:
            if (
                in_package or path.parent in (Path("."), Path("src"))
            ) and path.name in (CONFIG, "ruff.toml", ".ruff.toml"):
                raise ValueError(f"Unsupported additional configuration: {name}")
            if not in_package or not name.endswith(".py"):
                continue
        if kind != "blob" or mode not in ("100644", "100755"):
            raise ValueError(f"Expected a regular file: {name}")
        blobs[name] = oid
    if CONFIG not in blobs:
        raise ValueError("Missing pyproject.toml configuration")
    return blobs


def snapshot(root, revision, destination):
    """Use the same tracked inputs for the syntax tree and both lint runs."""
    commit = (
        git(root, "rev-parse", "--verify", "--end-of-options", revision + "^{commit}")
        .decode()
        .strip()
    )
    tree = git(root, "rev-parse", f"{commit}:{PACKAGE}").decode().strip()
    blobs = tracked_inputs(root, commit)
    paths = sorted(name for name in blobs if name != CONFIG)
    if not paths:
        raise ValueError("No tracked Python sources")
    for name in [CONFIG, *paths]:
        path = destination / name
        if not path.resolve().is_relative_to(destination.resolve()):
            raise ValueError("Unexpected source path")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as output:
            output.write(git(root, "cat-file", "blob", blobs[name]))
    with (destination / CONFIG).open("rb") as stream:
        tool = tomllib.load(stream).get("tool", {})
    ruff = tool.get("ruff", {}) if isinstance(tool, dict) else None
    if not isinstance(ruff, dict) or "extend" in ruff or ruff.get("force-exclude"):
        raise ValueError("Unsupported Ruff configuration for a fixed source selection")
    return {
        "revision": commit,
        "source_tree": tree,
        "package": PACKAGE,
        "config_path": CONFIG,
        "config_blob": blobs[CONFIG],
    }, paths


def reachable(start, edges):
    seen, pending = set(), [start]
    while pending:
        module = pending.pop()
        if module not in seen:
            seen.add(module)
            pending.extend(edges[module] - seen)
    return seen


def graph_report(edges):
    reverse = {module: set() for module in edges}
    for module, targets in edges.items():
        for target in targets:
            reverse[target].add(module)
    groups = []
    remaining = set(edges)
    while remaining:
        module = min(remaining)
        group = reachable(module, edges) & reachable(module, reverse)
        remaining.difference_update(group)
        if len(group) > 1:
            groups.append(sorted(group))
    groups.sort(key=lambda group: (-len(group), group))
    return {
        "edges": sum(map(len, edges.values())),
        "cyclic_groups": groups,
        "review_contract_consumers": len(reverse.get("review_contract", ())),
    }


def internal_targets(node, module, modules):
    """Yield the target module and any imported symbol for each internal alias."""
    if isinstance(node, ast.Import):
        for alias in node.names:
            package, _, target = alias.name.partition(".")
            if package == "attune_harness":
                yield target or "__init__", None
        return

    if node.level:
        parents = module.split(".")[:-1]
        if node.level > len(parents) + 1:
            raise ValueError(f"Relative import escapes package in {module}")
        prefix = parents[: len(parents) + 1 - node.level]
        base = ".".join([*prefix, node.module] if node.module else prefix)
    else:
        package, _, base = node.module.partition(".")
        if package != "attune_harness":
            return
    for alias in node.names:
        candidate = ".".join(filter(None, (base, alias.name)))
        if candidate in modules:
            target = candidate if node.module in (None, "attune_harness") else base
            yield target, None
        else:
            yield base or "__init__", alias.name


def analyze(sources):
    """Count import statements once, aliases separately, and unique graph edges."""
    modules = {name.removesuffix(".__init__"): name for name in sources}
    if len(modules) != len(sources):
        raise ValueError("Duplicate module name")
    all_edges = {name: set() for name in sources}
    outer_edges = {name: set() for name in sources}
    local = internal = private = relative_private = fields = 0
    for name, source in sources.items():
        pending = [(ast.parse(source, filename=name), False)]
        while pending:
            node, in_function = pending.pop()
            nested = in_function or isinstance(
                node, (ast.FunctionDef, ast.AsyncFunctionDef)
            )
            pending.extend((child, nested) for child in ast.iter_child_nodes(node))
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "fields"
            ):
                fields += 1
            if not isinstance(node, (ast.Import, ast.ImportFrom)):
                continue
            targets = list(internal_targets(node, name, modules))
            if in_function:
                local += 1
                internal += bool(targets)
            for target, symbol in targets:
                if target not in modules:
                    raise ValueError(
                        f"Unresolved internal import from {name} to {target}"
                    )
                target = modules[target]
                if target == name:
                    continue
                if symbol and symbol.startswith("_"):
                    private += 1
                    relative_private += bool(node.level)
                all_edges[name].add(target)
                if not in_function:
                    outer_edges[name].add(target)
    return {
        "files": len(sources),
        "lines": sum(len(source.splitlines()) for source in sources.values()),
        "function_imports": local,
        "internal_function_imports": internal,
        "private_names": private,
        "relative_private_names": relative_private,
        "fields_calls": fields,
        "all_imports": graph_report(all_edges),
        "outside_functions": graph_report(outer_edges),
    }


def verify_ruff_selection(root, paths):
    """Refuse comparisons when Ruff's directory scan picks different files."""
    listing = subprocess.check_output(
        ["ruff", "check", "--config", CONFIG, "--no-cache", "--show-files", PACKAGE],
        cwd=root,
    )
    selected = {Path(line) for line in listing.decode().splitlines()}
    if selected != {root / path for path in paths}:
        raise ValueError("Ruff file selection differs from the tracked Python sources")


def lint(root, paths, *, expanded=False):
    command = [
        "ruff",
        "check",
        "--config",
        CONFIG,
        "--no-cache",
        "--no-fix",
        "--output-format",
        "json",
    ]
    if expanded:
        command.extend(["--select", RULES])
    run = subprocess.run([*command, *paths], cwd=root, stdout=subprocess.PIPE)
    if run.returncode not in (0, 1):
        raise ValueError(f"Ruff failed with exit {run.returncode}")
    findings = json.loads(run.stdout)
    if not isinstance(findings, list) or bool(findings) != bool(run.returncode):
        raise ValueError("Unexpected Ruff report or exit code")
    counts, scores = Counter(), {}
    for finding in findings:
        code = finding["code"]
        if not code or code in ("E902", "invalid-syntax"):
            raise ValueError(f"Ruff could not analyze an input: {finding['message']}")
        counts[code] += 1
        if code == "C901":
            match = re.fullmatch(
                r"`(.+)` is too complex \((\d+) > \d+\)", finding["message"]
            )
            if not match:
                raise ValueError("Unrecognized Ruff C901 message")
            path = Path(finding["filename"]).relative_to(root).as_posix()
            scores[f"{path}:{finding['location']['row']}:{match[1]}"] = int(match[2])
    return {"total": len(findings), "by_rule": dict(counts), "complexity": scores}


def versions(directory):
    version = (
        subprocess.check_output(["ruff", "--version"], cwd=directory).decode().strip()
    )
    if not version:
        raise ValueError("Missing Ruff version")
    return {
        "implementation": platform.python_implementation(),
        "python": platform.python_version(),
        "system": platform.system(),
        "ruff": version,
    }


def measure(root, revision):
    with tempfile.TemporaryDirectory() as temporary:
        directory = Path(temporary).resolve()
        result, paths = snapshot(root, revision, directory)
        verify_ruff_selection(directory, paths)
        sources = {}
        for path in paths:
            name = ".".join(Path(path).relative_to(PACKAGE).with_suffix("").parts)
            if name in sources:
                raise ValueError(f"Duplicate module name: {name}")
            sources[name] = (directory / path).read_text(encoding="utf-8")
        result["source"] = analyze(sources)
        result["tools"] = versions(directory)
        result["configured"] = lint(directory, paths)
        result["advisory"] = lint(directory, paths, expanded=True)
        result["advisory_rules"] = RULES
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--revision", default="HEAD", help="Git revision in the current repository"
    )
    args = parser.parse_args()
    try:
        root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").decode().strip())
        result = measure(root, args.revision)
    except (
        OSError,
        ValueError,
        SyntaxError,
        subprocess.CalledProcessError,
        KeyError,
        TypeError,
    ) as exc:
        print(f"Measurement incomplete: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
