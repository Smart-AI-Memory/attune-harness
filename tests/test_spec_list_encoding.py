"""Verify that redirected Spec lists preserve user-entered text."""
# qualify: platform
from html import unescape
import io

from attune_harness.cli import main


def test_cp1252_list_preserves_task_name_and_objective(tmp_path, monkeypatch):
    plan = tmp_path / "plan.md"
    plan.write_text('<task id="demo" name="Café 東京"><objective>Vérifier 大阪</objective></task>', encoding="utf-8")
    with io.TextIOWrapper(io.BytesIO(), encoding="cp1252", errors="strict") as stream:
        monkeypatch.setattr("sys.stdout", stream)
        assert main(["spec", "present", "tasks", "--plan", str(plan)]) == 0
        stream.flush()
        row = stream.buffer.getvalue().decode("cp1252").splitlines()[-1]
        assert unescape(row) == "| ... | demo | Café 東京 | Vérifier 大阪 |"
