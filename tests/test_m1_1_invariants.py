"""Focused regression tests for M1.1 reliability and boundary invariants."""

import os
import subprocess
from threading import Thread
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


def test_run_store_save_preserves_primary_error_when_cleanup_fails(tmp_path, monkeypatch):
    store = RunStore(tmp_path / "run")
    record = {"schema_version": 1, "operation": "review", "status": "running"}

    def broken_replace(_src, _dst):
        raise OSError("disk full")

    original_unlink = type(store.path).unlink

    def broken_unlink(self, *args, **kwargs):
        if self.parent == store.directory and self != store.path:
            raise OSError("cleanup denied")
        return original_unlink(self, *args, **kwargs)

    monkeypatch.setattr("attune_harness.review_store._replace", broken_replace)
    monkeypatch.setattr(type(store.path), "unlink", broken_unlink)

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


def test_mcp_dispatch_preserves_root_persistence_error():
    class FailingStore:
        directory = None
        path = None

        def save(self, _record):
            raise PersistenceError("root disk failure")

    session = object.__new__(RetrievalSession)
    session.persistence_failed = False
    session.store = FailingStore()
    session.record = {"events": []}
    session.retrieval = None
    session.names = {"harness.retrieve": "retrieve"}

    with pytest.raises(PersistenceError, match="root disk failure"):
        session.dispatch("harness.retrieve", {"query": "test", "k": 1})
    assert session.persistence_failed is True
