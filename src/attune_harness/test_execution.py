"""Observed pytest outcomes using the existing supervised subprocess runner."""

from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import time

from . import process
from .review_contract import digest
from .test_scope import check_copy, copy_inputs, file_hash, fresh, relative_path

WORKER = Path(__file__).with_name("_pytest_worker.py")
IMPORT_OBSERVER = Path(__file__).with_name("_pytest_imports.py")


def artifact(directory: Path, name: str, data: bytes) -> dict:
    """Retain an immutable artifact before claiming completed execution."""
    path = directory / name
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    return {
        "path": name,
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
    }


def validate_artifacts(directory: Path, result: dict) -> None:
    """Prevent stale or missing output artifacts from satisfying a saved result."""
    for item in result["artifacts"]:
        if item.get("path") not in ("stdout.txt", "stderr.txt", "pytest.json"):
            raise ValueError("Unsupported test artifact")
        path = directory / item["path"]
        if file_hash(path) != item.get("sha256") or path.stat().st_size != item.get("bytes"):
            raise ValueError("Test artifact changed since execution")


def classify(result: process.ProcessResult, observed: dict | None) -> tuple[str, str]:
    """Distinguish process completion, test execution and evidence failures."""
    if result.failure in (
        "timeout_effects_unknown",
        "cancelled_before_start",
        "cancelled_effects_unknown",
        "interrupted_effects_unknown",
    ):
        return "interrupted", result.failure
    if result.failure not in (None, "nonzero_exit"):
        return "blocked", result.failure or "process failure"
    if not observed:
        return "blocked", "Missing pytest observer evidence; inspect process output."
    if observed["collection_errors"] or observed["setup_errors"]:
        return (
            "blocked",
            "Collection, setup or teardown failed; inspect the environment and fixtures.",
        )
    if observed["exit_code"] != result.returncode or not observed["session_started"]:
        return "blocked", "Pytest evidence does not establish this process execution."
    if observed["collect_only"]:
        return "blocked", "Tests were collected only; no passing execution is claimed."
    if result.returncode == 2:
        return "interrupted", "Pytest execution was interrupted."
    if result.returncode not in (0, 1, 5):
        return "blocked", "Pytest could not execute the accepted check."
    if observed["failed"]:
        return (
            "failed",
            "Test assertions failed; investigate expected behavior before changing assertions.",
        )
    if result.returncode == 1:
        return (
            "blocked",
            "Pytest reported a failure without an observed failing test call.",
        )
    if result.returncode == 5 or observed["passed"] == 0 or not observed["collected"]:
        return (
            "no_tests",
            "No test call completed; collected or skipped tests are not passing execution.",
        )
    return (
        "passed",
        "Passed within the selected test scope; broader correctness is not established.",
    )


def _import_names(path: str, roots: set[Path]) -> set[str]:
    """Map each captured path relative to the worker and pytest import roots."""
    parts = path.removesuffix(".py").split("/")
    if parts[-1] == "__init__":
        parts.pop()
    return {
        ".".join(parts[i:])
        for i in range(len(parts))
        if Path(*parts[:i]) in roots and all(p.isidentifier() for p in parts[i:])
    }


def _origin_path(value: str) -> Path:
    # Compare recorded paths lexically. Never reopen external files on replay.
    if not isinstance(value, str) or "\x00" in value or not Path(value).is_absolute():
        raise ValueError("Invalid module origin in pytest evidence")
    return Path(os.path.normpath(value))


def _external_package_conflict(
    source: str, observed: dict, external_roots: set[Path], captured: set[Path], copied: Path
) -> bool:
    """Check a possible package shadow without inferring a checkout import root."""
    parts = Path(source).parts
    for start in range(1, len(parts)):
        # Do not strip an explicit package prefix to match an unrelated
        # top-level import with the same basename.
        if copied.joinpath(*parts[:start], "__init__.py") in captured:
            break
        relative = Path(*parts[start:])
        module = relative.parent if relative.name == "__init__.py" else relative.with_suffix("")
        if not module.parts or not all(p.isidentifier() for p in module.parts):
            continue
        for location in observed.get(".".join(module.parts), ()):
            if location in captured:
                continue
            if any(root / relative == location for root in external_roots):
                return True
    return False


def _import_summary(request: dict, copied: Path, report: dict) -> str:
    """Check changed names against all captured paths, including unchanged rivals."""
    origins = report["module_origins"]
    roots = {Path("."), Path("src")}
    external_roots = set()
    startup = set()
    earlier = {}
    if "import_observer_sha256" in request["runner"]:
        paths = report.get("import_roots")
        unused = report.get("startup_only")
        earlier = report.get("earlier_origins")
        external = report.get("external_roots", [])
        if (
            not isinstance(paths, list)
            or not all(isinstance(p, str) for p in paths)
            or not isinstance(external, list)
            or not all(isinstance(p, str) for p in external)
            or not isinstance(unused, list)
            or not all(isinstance(n, str) and n in origins for n in unused)
            or not isinstance(earlier, dict)
            or not all(
                isinstance(n, str) and n and isinstance(items, list) and items
                for n, items in earlier.items()
            )
        ):
            raise ValueError("Invalid pytest import observations")
        if any(Path(p).is_absolute() for p in paths):
            raise ValueError("Configured pytest pythonpath outside captured inputs")
        roots.update(Path(relative_path(p)) for p in paths)
        original_root = request["snapshot"].get("root")
        for entry in external:
            ext_path = _origin_path(entry)
            external_roots.add(ext_path)
            if original_root and ext_path.is_relative_to(Path(original_root)):
                rel = ext_path.relative_to(Path(original_root))
                if rel != Path("."):
                    roots.add(rel)
        startup.update(unused)
    candidates = {}
    captured = set()
    for path, info in request["snapshot"]["files"].items():
        if info is not None and path.endswith(".py"):
            captured.add(copied / path)
            for name in _import_names(path, roots):
                candidates.setdefault(name, set()).add(copied / path)

    # Check for the live checkout even under aliases. A startup exemption
    # only applies to the final entry, never to earlier paths for that name.
    original = request["snapshot"].get("root")
    observed = {name: {_origin_path(p) for p in items} for name, items in earlier.items()}
    locations = {path for items in observed.values() for path in items}
    for name, origin in origins.items():
        path = _origin_path(origin)
        locations.add(path)
        if name not in startup:
            observed.setdefault(name, set()).add(path)
    matched = missing = ambiguous = 0
    for source in request["selection"]["changed_files"]:
        if not source.endswith(".py"):
            continue
        if original and Path(original) != copied and Path(original) / source in locations:
            raise ValueError(f"Changed module loaded outside captured inputs: {source}")
        names = _import_names(source, roots)
        verified = uncertain = False
        for name in names:
            for location in observed.get(name, ()):
                if location not in captured:
                    raise ValueError(f"Changed module loaded outside captured inputs: {source}")
                # A name (notably conftest) can refer to multiple captured
                # files. Only the exact, unambiguous path counts as a match.
                if location == copied / source and candidates.get(name) == {location}:
                    verified = True
                else:
                    uncertain = True
        # A test may add only the external root. An exact qualified path can
        # conflict with the change, but cannot establish which copy was intended.
        if external_roots and _external_package_conflict(source, observed, external_roots, captured, copied):
            raise ValueError(f"Possible changed module loaded outside captured inputs: {source}")
        if uncertain or not names:
            ambiguous += 1
        elif verified:
            matched += 1
        else:
            missing += 1

    if not (matched or missing or ambiguous):
        return ""
    return (
        f"Import evidence for changed Python files ({matched} matched the captured path, "
        f"{missing} not observed, {ambiguous} ambiguous). "
        "Import paths do not establish line coverage."
    )


def observe(path: Path, request: dict, copied: Path) -> dict | None:
    """Validate the worker report without adding host fields to its evidence."""
    if not path.exists():
        return None
    value = _read_observation(path, request, copied)
    _import_summary(request, copied, value)
    return value


def verify_saved_pass(directory: Path, request: dict, result: dict) -> str:
    """Re-evaluate a saved pass from its bound observer, including older receipts."""
    artifacts = [a for a in result.get("artifacts", []) if a.get("path") == "pytest.json"]
    if len(artifacts) != 1:
        raise ValueError("A saved pass requires one bound pytest.json artifact")
    copied = directory / "inputs"
    value = _read_observation(directory / "pytest.json", request, copied, artifacts[0])
    summary = {k: v for k, v in value.items() if k != "module_origins"}
    if summary != result.get("pytest"):
        raise ValueError("Saved result disagrees with the pytest observer")
    completed = process.ProcessResult(stdout="", stderr="", **result["process"])
    if classify(completed, value)[0] != "passed":
        raise ValueError("Pytest evidence does not support the saved pass")
    return _import_summary(request, copied, value)


def _read_observation(
    path: Path, request: dict, copied: Path, binding: dict | None = None
) -> dict:
    """Verify the exact bytes being parsed, even on a read-only inspection."""
    limit = 8 * 1024 * 1024
    if path.is_symlink() or not path.is_file() or path.stat().st_size > limit:
        raise ValueError("Invalid pytest evidence artifact")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Invalid pytest evidence artifact")
    if binding is not None and (
        len(data) != binding.get("bytes")
        or hashlib.sha256(data).hexdigest() != binding.get("sha256")
    ):
        raise ValueError("Test artifact changed since execution")
    value = json.loads(data.decode("utf-8"))
    if (
        value["token"] != digest(request)
        or value["cwd"] != str(copied)
        or value["manifest"] != digest(request["snapshot"])
        or value["operation"] != request["task_id"] + ":pytest:1"
    ):
        raise ValueError("Foreign pytest evidence")
    if Path(value["interpreter"]).absolute() != Path(request["runner"]["interpreter"]):
        raise ValueError(
            "The pytest worker reported a different interpreter path. "
            "Check the selected environment and create a new preview with "
            "--interpreter set to its absolute Python path without '..'."
        )
    if (
        type(value["exit_code"]) is not int
        or not isinstance(value["collected"], list)
        or any(not isinstance(node, str) for node in value["collected"])
        or not isinstance(value["module_origins"], dict)
    ):
        raise ValueError("Invalid pytest evidence structure")
    for name in (
        "calls",
        "passed",
        "failed",
        "skipped",
        "setup_errors",
        "collection_errors",
        "deselected",
    ):
        if type(value[name]) is not int or value[name] < 0:
            raise ValueError("Invalid pytest phase count")
    for name in ("collect_only", "session_started"):
        if type(value[name]) is not bool:
            raise ValueError("Invalid pytest mode")
    if value["calls"] < value["passed"] + value["failed"]:
        raise ValueError("Inconsistent test call evidence")
    if any(
        node.split("::")[0] not in request["selection"]["selected"]
        for node in value["collected"]
    ):
        raise ValueError("Pytest collected outside the selected test files")
    return value


def execution_environment() -> dict[str, str]:
    """Supply the test profile's finite environment for the current OS."""
    environment = {
        "PATH": "/usr/bin:/bin",
        "LANG": "C.UTF-8",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
        "ATTUNE_USAGE_PING": "0",
        "ATTUNE_VERSION_CHECK": "0",
    }
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        from .windows_effects import absolute_path, relative

        query = ctypes.WinDLL("kernel32", use_last_error=True).GetSystemWindowsDirectoryW
        query.argtypes = [wintypes.LPWSTR, wintypes.UINT]
        query.restype = wintypes.UINT
        buffer = ctypes.create_unicode_buffer(32768)
        size = query(buffer, len(buffer))
        path = buffer.value
        if (
            not 0 < size < len(buffer)
            or size != len(path.encode("utf-16-le")) // 2
            or not absolute_path(path)
        ):
            raise ValueError("Cannot establish the system Windows directory")
        relative(path[3:].replace("\\", "/"))
        del environment["PATH"]
        environment.update(SystemRoot=path, PYTHONUTF8="1")
    return environment


def run_tests(request: dict, directory: Path, *, cancel=None) -> dict:
    """Execute one accepted snapshot and retain its real process/pytest evidence."""
    started = time.monotonic()
    copied = directory / "inputs"
    copy_inputs(request["snapshot"], copied)
    check_copy(request["snapshot"], copied)
    if not fresh(request["snapshot"]):
        raise ValueError("Stale source before test dispatch")
    runner = request["runner"]
    worker_output = directory / "pytest.json"
    if worker_output.exists() or worker_output.is_symlink():
        raise ValueError("Pytest evidence destination already exists")
    # Avoid an empty file list accidentally invoking pytest's whole-project discovery.
    paths = request["selection"]["selected"]
    if not paths:
        paths = [".attune-empty-tests"]
        (copied / paths[0]).mkdir()
    argv = (
        runner["interpreter"],
        "-B",
        *([str(IMPORT_OBSERVER)] if "import_observer_sha256" in runner else []),
        str(WORKER),
        str(copied),
        str(worker_output),
        digest(request),
        digest(request["snapshot"]),
        request["task_id"] + ":pytest:1",
        "--rootdir",
        str(copied),
        "-p",
        "no:cacheprovider",
        *sum((["-p", plugin] for plugin in runner["plugins"]), []),
        *runner["pytest_args"],
        *paths,
    )
    environment = execution_environment()
    result = process.invoke(
        argv,
        "",
        cwd=copied,
        timeout=runner["timeout"],
        max_output_bytes=runner["max_output_bytes"],
        environment=environment,
        cancel=cancel,
        capture_interrupt=True,
    )
    artifacts = [
        artifact(directory, "stdout.txt", result.stdout.encode("utf-8")),
        artifact(directory, "stderr.txt", result.stderr.encode("utf-8")),
    ]
    observed, evidence_error = None, None
    try:
        observed = observe(worker_output, request, copied)
        check_copy(request["snapshot"], copied)
        if not fresh(request["snapshot"]):
            raise ValueError("Original source/test/config changed during execution")
        if file_hash(WORKER) != runner["worker_sha256"] or (
            "import_observer_sha256" in runner
            and file_hash(IMPORT_OBSERVER) != runner["import_observer_sha256"]
        ):
            raise ValueError("Pytest observer changed during execution")
        if (
            file_hash(Path(runner["interpreter"]).resolve())
            != runner["interpreter_sha256"]
        ):
            raise ValueError("Interpreter changed during execution")
    except (OSError, ValueError, TypeError, KeyError) as exc:
        evidence_error = str(exc)
    if worker_output.exists() and not worker_output.is_symlink():
        artifacts.append(
            {
                "path": "pytest.json",
                "sha256": file_hash(worker_output),
                "bytes": worker_output.stat().st_size,
            }
        )
    outcome, detail = classify(result, observed)
    if evidence_error:
        outcome, detail = "blocked", evidence_error
    return {
        "outcome": outcome,
        "detail": detail,
        "request_digest": digest(request),
        "snapshot_digest": digest(request["snapshot"]),
        "process": {
            k: v for k, v in asdict(result).items() if k not in ("stdout", "stderr")
        },
        "cwd": str(copied),
        "environment": environment,
        "pytest": (
            {k: v for k, v in observed.items() if k != "module_origins"}
            if observed
            else None
        ),
        "artifacts": artifacts,
        "output_complete": result.failure not in ("output_limit", "invalid_utf8"),
        "elapsed_seconds": time.monotonic() - started,
        "model_calls": 0,
    }
