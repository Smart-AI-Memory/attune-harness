"""Focused regression tests for M1.1 reliability and boundary invariants."""

import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from threading import Event, Thread
import time

import pytest

from attune_harness import gui, plan_oauth
from attune_harness.features import FeatureUnavailable
from attune_harness.mcp_server import RetrievalSession
from attune_harness.review_store import PersistenceError, RunStore


def test_run_store_save_requires_active_writer_lease(tmp_path):
    store = RunStore(tmp_path / "run")
    record = {"schema_version": 1, "operation": "review", "status": "running"}
    with pytest.raises(PersistenceError, match="active writer lease"):
        store.save(record)
    assert not store.path.exists()
    with store.lease():
        store.save(record)
    assert store.path.is_file()


def test_writer_lease_covers_in_flight_publication(tmp_path, monkeypatch):
    from attune_harness import review_store

    store = RunStore(tmp_path / "run")
    other = RunStore(store.directory, existing=True)
    leased, replacing, exiting, released, resume = (Event() for _ in range(5))
    replace = review_store._replace

    def paused_replace(source, target):
        replacing.set()
        assert resume.wait(5)
        replace(source, target)

    def owner():
        with store.lease():
            leased.set()
            assert replacing.wait(5)
            exiting.set()
        released.set()

    monkeypatch.setattr(review_store, "_replace", paused_replace)
    with ThreadPoolExecutor(max_workers=2) as pool:
        holder = pool.submit(owner)
        assert leased.wait(5)
        writer = pool.submit(store.save, {"schema_version": 1, "value": "first"})
        try:
            assert exiting.wait(5)
            assert not released.wait(0.2)
            with pytest.raises(PersistenceError, match="busy"):
                with other.lease(retry_seconds=0):
                    pytest.fail("A second writer acquired the lease during publication")
        finally:
            resume.set()
        writer.result(timeout=5)
        holder.result(timeout=5)
    with other.lease(retry_seconds=0):
        assert review_store.read_record(other.directory)["value"] == "first"
        other.save({"schema_version": 1, "value": "next"})
    assert review_store.read_record(other.directory)["value"] == "next"


@pytest.mark.parametrize("operation", ["exists", "unlink"])
def test_run_store_save_preserves_primary_error_when_cleanup_fails(tmp_path, monkeypatch, operation):
    store = RunStore(tmp_path / "run")
    record = {"schema_version": 1, "operation": "review", "status": "running"}

    def broken_replace(_src, _dst):
        raise OSError("disk full")

    original = getattr(type(store.path), operation)

    def broken_cleanup(self, *args, **kwargs):
        if self.parent == store.directory and self != store.path:
            raise OSError("cleanup denied")
        return original(self, *args, **kwargs)

    monkeypatch.setattr("attune_harness.review_store._replace", broken_replace)
    monkeypatch.setattr(type(store.path), operation, broken_cleanup)

    with store.lease():
        with pytest.raises(PersistenceError, match="disk full") as exc_info:
            store.save(record)
    assert "cleanup denied" not in str(exc_info.value)


@pytest.mark.skipif(os.name != "posix", reason="plan_oauth uses POSIX process groups (os.killpg)")
def test_plan_oauth_request_handles_process_lookup_error_on_cleanup(monkeypatch):
    waited = []

    class ExitingChild:
        pid = 999999

        def communicate(self, _payload, timeout=None):
            raise subprocess.TimeoutExpired(cmd="worker", timeout=timeout or 1)

        def poll(self):
            return None

        def wait(self, timeout=None):
            waited.append(timeout)
            return 0

    def missing_group(_pid, _sig):
        raise ProcessLookupError("already exited")

    monkeypatch.setattr(plan_oauth, "tls_bundle", lambda: "/tmp/ca.pem")
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **k: ExitingChild())
    monkeypatch.setattr(os, "killpg", missing_group)

    with pytest.raises(FeatureUnavailable, match="Plan authorization transport failed"):
        plan_oauth.request("https://auth.openai.com/.well-known/openid-configuration", time.monotonic() + 5)
    assert waited == [None]


@pytest.mark.skipif(os.name != "posix", reason="plan_oauth uses POSIX process groups")
@pytest.mark.parametrize("exit_mode", ["wait", "kill", "denied"])
def test_plan_oauth_permission_error_does_not_resignal_reaped_child(monkeypatch, exit_mode):
    calls = []

    class Child:
        pid = 999999

        def communicate(self, _payload, timeout=None):
            raise subprocess.TimeoutExpired("worker", timeout)

        def poll(self):
            return None

        def wait(self, timeout=None):
            calls.append("wait")
            if exit_mode != "wait" and "kill" not in calls:
                raise subprocess.TimeoutExpired("worker", timeout)
            return 0

        def kill(self):
            calls.append("kill")
            if exit_mode == "denied":
                raise PermissionError("denied")

    def denied(_pid, _sig):
        calls.append("group")
        raise PermissionError("denied")

    monkeypatch.setattr(subprocess, "Popen", lambda *a, **k: Child())
    monkeypatch.setattr(os, "killpg", denied)
    with pytest.raises(FeatureUnavailable, match="Could not open the plan consent browser") as exc:
        plan_oauth.open_browser("https://example.invalid", time.monotonic() + 5)
    if exit_mode == "denied":
        assert calls == ["group", "wait", "kill"]
        assert exc.value.__notes__ == ["Could not confirm plan helper termination"]
    elif exit_mode == "wait":
        assert calls == ["group", "wait"]
    else:
        assert calls == ["group", "wait", "kill", "wait"]


import test_work_contract as contracts

work = contracts.work


def test_gui_post_enforces_boundary_and_auth_before_mode_errors(work):
    from test_gui import request

    contracts.make(work)
    directory = work[2]["directory"]
    with gui.CompanionServer([directory]) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            # Unauthenticated POST to a disabled /build/ route or read-only /decision/ route
            # must return 403 rather than leaking 404/405 server mode.
            assert request(server, "/build/start", token=False, method="POST")[0] == 403
            assert request(server, "/decision/open", token=False, method="POST")[0] == 403
            assert request(
                server, "/decision/open", token=True,
                headers={"Origin": "https://foreign.example"}, method="POST"
            )[0] == 403
        finally:
            server.shutdown()
            thread.join(timeout=2)


def test_mcp_dispatch_preserves_root_persistence_error(tmp_path, monkeypatch):
    from attune_harness import voyage_retrieval

    writes = []

    class FailingStore:
        directory = tmp_path

        def save(self, record):
            writes.append(record["events"][-1]["state"])
            if len(writes) > 1:
                raise PersistenceError("secondary failure")

    def failed_retrieval(*args, **kwargs):
        raise PersistenceError("root disk failure")

    monkeypatch.setattr(voyage_retrieval, "retrieve_voyage", failed_retrieval)
    session = object.__new__(RetrievalSession)
    session.persistence_failed = False
    session.store = FailingStore()
    session.record = {"events": []}
    session.retrieval = {"index": "test"}
    session.allow_provider = False
    session.names = {"harness.retrieve": "retrieve"}

    with pytest.raises(PersistenceError, match="root disk failure"):
        session.dispatch("harness.retrieve", {"query": "test", "k": 1})
    assert session.persistence_failed is True
    session.finish()
    assert writes == ["pending"]
    with pytest.raises(PersistenceError, match="dispatch is stopped"):
        session.invoke("harness.retrieve", {"query": "test", "k": 1})
