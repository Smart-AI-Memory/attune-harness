"""Exercise the static Help Center artifact and its failure boundaries."""

import importlib.util
from html import unescape
import json
from pathlib import Path
import shutil

import pytest

pytest.importorskip(
    "markdown", reason="Install help/requirements.txt for the documentation build"
)
ROOT = Path(__file__).resolve().parents[1]
ARCHIVED_PRACTICE = {"start-and-continue", "plan-and-accept", "research", "save-and-resume"}
spec = importlib.util.spec_from_file_location(
    "build_help", ROOT / "scripts/build_help.py"
)
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


@pytest.mark.parametrize(
    ("status", "published_version"),
    [("published", "1.5.1"), ("preparation", "1.5.0")],
)
def test_all_current_routes_and_contents_links_work(
    tmp_path, status, published_version
):
    content = tmp_path / "content"
    shutil.copytree(ROOT / "help", content)
    manifest_path = content / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest.update(status=status, published_version=published_version)
    for topic in manifest["topics"]:
        if topic["slug"] in {"get-started", "dependencies"}:
            topic["status"] = "preparation"  # Exercise unreleased topic labels too.
        elif topic["slug"] in {"troubleshooting", "ai-tools-and-integrations"}:
            topic.pop("status", None)
            topic.pop("version", None)  # Exercise unchanged historical reference default.
    manifest_path.write_text(json.dumps(manifest))
    record = builder.build_site(tmp_path / "site", content)
    assert record["version"] == "1.5.1"
    assert record["status"] == status
    assert record["published_version"] == published_version
    assert record["pages"] == 15
    directory = tmp_path / "site/harness/help"
    files = list(directory.rglob("index.html"))
    assert len(files) == 15
    for page in files:
        text = page.read_text()
        assert text.count("<h1>") == 1
        if page.parent == directory:
            assert 'aria-label="On this page"' not in text
            assert f'Current published setup: <strong>Harness {published_version}</strong>' in text
        else:
            assert (
                'class="goal-index"'
                if page.parent.name == "goals"
                else 'aria-label="On this page"'
            ) in text
        assert 'id="main-content" tabindex="-1"' in text
        assert 'src="/harness/help/code-copy.js"' in text
        if page.parent == directory:
            assert "ATTUNE HARNESS · 1.5.1" not in text
        elif page.parent.name in {"1-5-1", *ARCHIVED_PRACTICE}:
            assert "Archived guide:" in text
            assert "published <strong>Harness 1.5.1</strong>" in text
        elif page.parent.name == "goals":
            assert (
                "Published guidance."
                if status == "published"
                else "Preparation only; this version is not yet released"
            ) in text
        elif page.parent.name == "1-5-1-preparation":
            assert "Harness 1.5.1 preparation before publication" in text
            assert "Archived guide:" in text
        elif page.parent.name == "1-7-0-preparation":
            assert "Archived guide:" in text
            assert "Harness 1.7.0 preparation before publication" in text
        elif page.parent.name == "get-started":
            assert "<h1>Get started with Harness</h1>" in text
        elif page.parent.name == "dependencies":
            assert "Guidance target: <strong>Harness 1.10.1</strong> preparation" in text
            assert "attune-harness[redis]==1.10.1" in text
            assert "attune-harness[redis]==1.5.1" not in text
        else:
            assert (
                "published <strong>Harness 1.5.0</strong>"
                if page.parent.name == "1-5-0"
                else (
                    "published <strong>Harness 1.5.1</strong>"
                    if status == "published"
                    else "Guidance target: <strong>Harness 1.5.1</strong> preparation"
                )
            ) in text
        assert (
            '<meta name="robots" content="index,follow">'
            if status == "published"
            and page.parent.name not in {
                "1-5-0", "1-5-1", "1-5-1-preparation", "1-7-0-preparation",
                "get-started", "dependencies", *ARCHIVED_PRACTICE
            }
            else '<meta name="robots" content="noindex,follow">'
        ) in text
    reference = (directory / "ai-tools-and-integrations/index.html").read_text()
    for anchor in (
        "plan-accept-then-build",
        "preview-approve-then-test",
        "memory-subcommands",
    ):
        assert f'id="{anchor}"' in reference
        assert f'href="#{anchor}"' in reference
    assert "--session-dir SESSION_DIR" in reference
    planning = (directory / "plan-and-accept/index.html").read_text()
    assert 'id="how-does-a-sample-plan-become-accepted"' in planning
    assert (
        "Approve this work request"
        in (directory / "start-and-continue/index.html").read_text()
    )
    assert (directory / "verification.json").is_file()
    assert (directory / "code-copy.js").read_bytes() == (
        ROOT / "help/code-copy.js"
    ).read_bytes()
    assert record["sources"]["code-copy.js"]
    assert (directory / "preparation.json").read_bytes() == (
        ROOT / "help/preparation.json"
    ).read_bytes()
    assert (directory / "release-1.5.1.json").read_bytes() == (
        ROOT / "help/release-1.5.1.json"
    ).read_bytes()
    landing = (directory / "index.html").read_text()
    assert "Documentation archive" in landing
    assert '<h2><a href="/harness/help/1-5-0/">' not in landing
    assert '<h2><a href="/harness/help/1-5-1-preparation/">' not in landing
    assert (
        "Harness 1.5.1 preparation"
        in (directory / "1-5-1-preparation/index.html").read_text()
    )
    assert 'id="completed-assessment-evidence-in-151-preparation"' in reference
    assert (
        'href="/harness/help/1-5-1-preparation/"'
        in (directory / "archive/index.html").read_text()
    )


def test_current_start_is_prominent_without_relabeling_older_guides(tmp_path):
    builder.build_site(tmp_path / "site")
    root = tmp_path / "site/harness/help"
    start = (root / "get-started/index.html").read_text()
    assert '<h1>Get started with Harness</h1>' in start
    assert '<meta name="robots" content="noindex,follow">' in start
    assert "Guidance target: <strong>Harness 1.10.1</strong> preparation" in start
    assert "Unpublished; use published 1.10.0 until release." in start
    assert 'class="help-version-note"' in start
    for topic in ("get-started", "dependencies", "troubleshooting", "ai-tools-and-integrations"):
        current = (root / topic / "index.html").read_text()
        assert "/blob/v1.9.0/" not in current
        assert "/tree/v1.9.0" not in current
    dependencies = (root / "dependencies/index.html").read_text()
    assert "Guidance target: <strong>Harness 1.10.1</strong> preparation" in dependencies
    assert 'content="noindex,follow"' in dependencies
    assert "Current release: Harness <strong>1.10.0</strong>" in start
    assert '<details class="help-contents"><summary>On this page</summary>' in start
    install = start.index('<h2 id="install-harness">')
    verify = start.index('<h2 id="check-a-local-result">')
    connect = start.index('<h2 id="connect-your-assistant">')
    practice_link = 'href="/harness/help/get-started/#set-up-the-practice-folder"'
    practice = start.index('<h2 id="set-up-the-practice-folder">')
    bundle = start.index('href="/harness/learn/reporting/assets/reporting-practice.zip"')
    select_python = start.index('COURSE_PYTHON=')
    continue_course = start.index('href="/harness/learn/reporting/">Continue to the reporting course')
    assert install < verify < practice < bundle < select_python < continue_course < connect
    assert '.venv/bin/activate' not in start
    assert 'Activate.ps1' not in start
    assert 'cpython-3.12-windows-x86_64-none' in start
    assert '.venv\\Scripts\\python.exe' in start
    assert 'href="/harness/learn/reporting/02-build/"' not in start
    assert 'href="/harness/learn/reporting/setup.html"' not in start
    assert "attune-harness==1.5.1" not in start
    landing = (root / "index.html").read_text()
    archive = (root / "archive/index.html").read_text()
    assert "/releases/latest" not in landing
    guide = "/blob/c5dce60f1670efe21073fc6ef868401c3906710b/docs"
    assert f"{guide}/release-notes-1.10.0.md" in landing
    assert "/blob/v1.10.1/docs/installation.md#install-1101-with-pipx-or-a-virtual-environment" in start
    assert "/blob/v1.10.1/docs/installation.md#upgrade-and-keep-a-rollback-path" in start
    assert "https://pypi.org/project/attune-harness/1.10.0/#files" in landing
    assert "/blob/v1.10.1/docs/installation.md#check-a-local-result" in start
    for name in ("troubleshooting", "ai-tools-and-integrations"):
        page = (root / name / "index.html").read_text()
        assert "Guidance target: <strong>Harness 1.10.1</strong> preparation" in page
        assert 'content="noindex,follow"' in page
    windows = unescape(start[start.index('id="powershell-on-windows"'):start.index('id="macos-or-linux"')])
    assert r"Join-Path (uv tool dir) 'attune-harness\Scripts\python.exe'" in windows
    assert windows.index('& $harnessPython -c') < windows.index('& $harnessPython -m attune_harness')
    assert "win-amd64" in windows and "1.10.1" in windows
    assert '<p class="help-course-action"><a class="help-featured-nav" ' + practice_link in landing
    assert 'href="/harness/help/1-7-0-preparation/"' not in landing
    assert 'href="/harness/help/1-7-0-preparation/"' in archive
    assert "Published 1.7.0 onboarding source" in archive
    assert 'href="/harness/help/release-1.6.0.json"' in archive
    assert (root / "release-1.6.0.json").read_bytes() == (
        ROOT / "help/release-1.6.0.json"
    ).read_bytes()
    assert "uv tool install --python 3.12 'attune-harness==1.10.1'\n" in unescape(start)
    assert 'href="/harness/help/get-started/" aria-current="page"' in start
    assert '<p class="help-prompt-label">Example prompt</p>' in start
    assert '<p data-copy-prompt>Use Harness to help me plan an update' in start
    assert '<p class="help-tip"><strong>Tip</strong> Use <strong><code>status</code>' in start
    for path in root.rglob("index.html"):
        text = path.read_text()
        get_started_nav = text.index(
            'class="help-featured-nav" href="/harness/help/get-started/"'
        )
        practice_nav = text.index('class="help-featured-nav" ' + practice_link)
        goals_nav = text.index('class="help-featured-nav" href="/harness/help/goals/"')
        assert get_started_nav < practice_nav < goals_nav
    aliases = builder.PageLinks(start).ids
    assert {
        "set-up-an-isolated-environment",
        "install-harness-160",
        "install-harness-170",
        "choose-the-next-outcome",
        "prepare-the-release-examples",
        "build-your-first-report-offline",
        "prepare-the-151-practice-examples",
        "sources-and-verification-limits",
        "prepare-for-160-separately",
        "review-170-preparation-separately",
    }.issubset(aliases)
    published = (root / "1-5-1/index.html").read_text()
    assert '<h1>Harness 1.5.1 — published guide</h1>' in published
    assert 'published <strong>Harness 1.5.1</strong>' in published
    archived_setup = 'href="/harness/help/1-5-1/#prepare-the-151-practice-examples"'
    assert archived_setup in start and archived_setup in archive
    assert 'id="prepare-the-151-practice-examples"' in published
    assert "python -m pip install 'attune-harness==1.5.1'" in unescape(published)
    for slug in ARCHIVED_PRACTICE:
        link = f'href="/harness/help/{slug}/"'
        assert link not in start and link not in landing
        assert link in published
        assert archived_setup in (root / slug / "index.html").read_text()
    assert archived_setup in (root / "1-7-0-preparation/index.html").read_text()
    assert (root / "release-1.5.1.json").read_bytes() == (
        ROOT / "help/release-1.5.1.json"
    ).read_bytes()


def test_improve_direct_entry_checks_version_and_preserves_platform_command(tmp_path):
    builder.build_site(tmp_path / "site")
    page = (tmp_path / "site/harness/help/get-started/index.html").read_text()
    section = unescape(page[page.index('<h2 id="improve-a-workflow">'):
                            page.index('<h2 id="set-up-the-practice-folder">')])
    catalog = '& $harnessPython -m attune_harness --help-all'
    fallback = '"$harness_executable" --help-all'
    short = 'attune-harness --help-all'
    link = '#review-a-measured-improvement'
    # Opening this anchor directly must not skip the version/install check.
    assert '1.10.1' in section
    assert 'href="#check-a-local-result"' in section
    assert 'href="#install-harness"' in section
    assert section.index('stop') < section.index(catalog)
    assert section.index(catalog) < section.index(fallback) < section.index(short, section.index(fallback))
    assert section.index('If the list omits') < section.index(link)
    assert 'in the same PowerShell session' in section


def test_goal_projection_preserves_navigation_controls_and_historical_evidence(
    tmp_path,
):
    builder.build_site(tmp_path / "site")
    root = tmp_path / "site/harness/help"
    text = (root / "goals/index.html").read_text()
    structure = builder.PageLinks(text)
    for identity in (
        "compare",
        "review-copy",
        "output-details",
        "wording-choices",
        "spec-output",
    ):
        assert "project-spec" in structure.detail_owners[identity]
    assert len(structure.testing_owners) == 6
    assert all("check-change" in owners for owners in structure.testing_owners)
    assert text.count('class="goal-item"') == 21
    assert text.count('class="testing-goal"') == 6
    assert text.index('href="#research-question"') < text.index(
        'href="#feature-request"'
    )
    assert "Learn before you build" in text
    assert 'src="/harness/help/goals/controls.js"' in text
    assert 'type="application/json" id="goal-guide-data"' in text
    assert "unapproved" in text and "captured from Harness 1.5.0" in text
    state = json.loads((root / "assets/state-check.json").read_text())
    assert state["acceptance"] is None and state["status"] == "draft"
    assert state["planning_or_build_present"] is False
    for name in builder.GOAL_ASSETS:
        assert (root / "assets" / name).read_bytes() == (
            ROOT / "help/assets" / name
        ).read_bytes()
    assert (root / "verification.json").read_bytes() == (
        ROOT / "help/verification.json"
    ).read_bytes()
    assert 'href="/harness/help/goals/"' in (root / "index.html").read_text()


def test_broken_rendered_structure_and_wrong_disclosure_ownership_are_refused():
    with pytest.raises(ValueError, match="Unbalanced rendered HTML"):
        builder.validate_pages({"": "<details><section></div></section></details>"})
    body = '<details id="project-spec"></details>' + "".join(
        f'<div id="{identity}"></div>'
        for identity in (
            "compare",
            "review-copy",
            "output-details",
            "wording-choices",
            "spec-output",
        )
    )
    body += (
        '<details id="check-change">'
        + '<details class="testing-goal"></details>' * 6
        + "</details>"
    )
    with pytest.raises(ValueError, match="owning disclosure"):
        builder.validate_pages({"goals": body})


@pytest.mark.parametrize(
    "defect", ["script", "event", "binding", "count", "asset", "source"]
)
def test_invalid_goal_source_refuses_before_export(tmp_path, defect):
    content = tmp_path / "content"
    shutil.copytree(ROOT / "help", content)
    master = content / "goals/guide.html"
    text = master.read_text()
    if defect == "script":
        text += "<script>window.invalid = true</script>"
    elif defect == "event":
        text += '<button onclick="run()">Bad control</button>'
    elif defect == "binding":
        text = text.replace('id="wording-choices"', 'id="missing-choices"')
    elif defect == "count":
        text = text.replace('class="goal-item"', 'class="removed-goal"', 1)
    elif defect == "asset":
        text = text.replace(
            'src="/harness-help-assets/intake-filled.jpg"',
            'src="/harness-help-assets/missing.jpg"',
        )
    elif defect == "source":
        manifest = json.loads((content / "manifest.json").read_text())
        manifest["topics"][0]["source"] = "../outside.html"
        (content / "manifest.json").write_text(json.dumps(manifest))
    master.write_text(text)
    with pytest.raises(ValueError):
        builder.build_site(tmp_path / "site", content)
    assert not (tmp_path / "site").exists()


def test_worksheet_data_cannot_close_its_json_script(tmp_path):
    content = tmp_path / "content"
    shutil.copytree(ROOT / "help", content)
    data = json.loads((content / "goals/data.json").read_text())
    data["initial"] += '</script><script id="injected">bad()</script>'
    (content / "goals/data.json").write_text(json.dumps(data))
    builder.build_site(tmp_path / "site", content)
    text = (tmp_path / "site/harness/help/goals/index.html").read_text()
    assert '<script id="injected">' not in text
    assert "\\u003c/script>" in text


def test_invalid_legacy_heading_alias_refuses_a_build(tmp_path):
    content = tmp_path / "content"
    shutil.copytree(ROOT / "help", content)
    manifest = json.loads((content / "manifest.json").read_text())
    manifest["overview_anchors"] = {"old": "missing"}
    (content / "manifest.json").write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="Missing target"):
        builder.build_site(tmp_path / "site", content)


def test_broken_local_route_and_fragment_refuse_before_writing(tmp_path):
    for href in ("/harness/help/missing/", "/harness/help/#missing"):
        with pytest.raises(ValueError, match="Broken Help Center link"):
            builder.validate_pages({"": f'<a href="{href}">Go</a>'})
    assert not (tmp_path / "site").exists()


def test_existing_output_and_symlink_parent_are_refused(tmp_path):
    output = tmp_path / "site"
    output.mkdir()
    receipt = output / "receipt.txt"
    receipt.write_text("retained")
    with pytest.raises(ValueError, match="existing evidence"):
        builder.build_site(output)
    assert receipt.read_text() == "retained"
    link = tmp_path / "alias"
    try:
        link.symlink_to(output, target_is_directory=True)
    except OSError:
        pytest.skip("Symlink creation is unavailable")
    with pytest.raises(ValueError, match="canonical"):
        builder.build_site(link / "new-output")


@pytest.mark.parametrize("slug", ["../outside", "a/b", "duplicate"])
def test_manifest_path_escape_and_duplicate_routes_are_refused(tmp_path, slug):
    content = tmp_path / "content"
    content.mkdir()
    (content / "manifest.json").write_text(
        json.dumps({"topics": [{"slug": slug}, {"slug": slug}]})
    )
    with pytest.raises(ValueError, match="unique, simple"):
        builder.build_site(tmp_path / "site", content)
    assert not (tmp_path / "site").exists()


def test_nested_duplicate_and_fenced_headings_have_correct_anchors(tmp_path):
    content = tmp_path / "content"
    shutil.copytree(ROOT / "help", content)
    source = content / "get-started.md"
    source.write_text(
        source.read_text()
        + "\n\n## Same\n\n### Nested\n\n## Same\n\n```text\n## Fenced\n```\n"
    )
    builder.build_site(tmp_path / "site", content)
    text = (tmp_path / "site/harness/help/get-started/index.html").read_text()
    assert 'id="same"' in text and 'id="same_1"' in text and 'id="nested"' in text
    assert 'id="fenced"' not in text
    assert "## Fenced" in text


def test_export_is_reproducible(tmp_path):
    first = builder.build_site(tmp_path / "first")
    second = builder.build_site(tmp_path / "second")
    assert first == second
    for path in (tmp_path / "first").rglob("*"):
        if path.is_file():
            assert (
                path.read_bytes()
                == (
                    tmp_path / "second" / path.relative_to(tmp_path / "first")
                ).read_bytes()
            )
