"""Host-side consumers of data that a sandbox wrote (planned change PC-16, backlog task BL-05).

Every finding is described in `research/audits/host-consumers.md` under the id used here (HC-nn). A test that is marked
`xfail(strict=True)` documents a problem that exists in the baseline: it asserts the behaviour we want, and it is expected to
fail today. Product behaviour is NOT changed by this file (decision D-020). When a problem is fixed under its own planned
change, its test starts to pass, strict mode reports that as a failure, and the marker is removed in the same commit.
All of HC-01 to HC-12 have been fixed that way (PC-18 to PC-29, decision D-024), so no `xfail` remains here; each test says
which change fixed it. HC-13 and OB-1 are limitations (D-024) and have no test here.

Unmarked tests are controls: they show that the harness itself works, so that a failing `xfail` test means "the product has the
problem" and not "the test is broken". Docker-free: the sandbox is replaced by a stand-in that runs the same scripts on a local
directory.
"""
import base64
import json
import os
import re
import subprocess
import sys
import time
import types
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from minilocker.agent.hooks import CheckContext, write_files
from minilocker.api.app import create_app
from minilocker.artifacts import MemoryArtifactStore, export_workspace
from minilocker.ledger.chain import Ledger
from minilocker.ledger.report import build_report
from minilocker.sandbox import measure
from minilocker.sandbox.browser import BrowserSandbox
from minilocker.sandbox.docker_provider import ExecResult, RawResult, Sandbox
from minilocker.scenarios import repo_fix_v2 as v2
from minilocker.trust import Canaries

ROOT = Path(__file__).resolve().parents[2]
SECRET = "sk-real-0123456789abcdefXYZ"
TID = "0123abcd"


# ---------------------------------------------------------------------------------------------------------------------
# A stand-in sandbox for the scripts in sandbox/measure.py: it runs them on a local directory instead of in a container.
# ---------------------------------------------------------------------------------------------------------------------
class LocalAuditBox:
    name, dead = "local-audit", False

    def __init__(self, tmp_path):
        self.ws, self.tmp = tmp_path / "workspace", tmp_path / "tmp"
        self.ws.mkdir()
        self.tmp.mkdir()

    def put(self, rel: bytes, data: bytes, under="ws"):
        base = os.fsencode(str(self.ws if under == "ws" else self.tmp))
        path = os.path.join(base, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        try:
            with open(path, "wb") as f:
                f.write(data)
        except OSError as e:                       # for example a file system that refuses names that are not UTF-8
            pytest.skip(f"this file system cannot hold that name: {e}")

    def local(self, text: str) -> str:
        return (text.replace('"/workspace"', repr(str(self.ws))).replace('"/tmp"', repr(str(self.tmp)))
                .replace('os.listdir("/proc")', "[]"))

    def exec_capped(self, argv, timeout_s=30, max_bytes=4_000_000):
        script = self.local(argv[argv.index("-c") + 1])
        rest = [a.replace("/tmp/", str(self.tmp) + "/", 1) if a.startswith("/tmp/") else a for a in argv[argv.index("-c") + 2:]]
        p = subprocess.run([sys.executable, "-I", "-c", script, *rest], capture_output=True)
        out = p.stdout[:max_bytes]
        return RawResult(p.returncode, out, p.stderr, False, len(p.stdout) > max_bytes)

    def exec(self, cmd, timeout_s=30):
        return ExecResult(0, "", "", False)

    def measure(self):
        raise RuntimeError("no cgroup here")       # the stats and Docker parts are reported as incomplete; not under test


def audit_of(box, canaries=None):
    return measure.audit(box, kind="code", real={"LLM_API_KEY": SECRET}, canaries=canaries, baseline={})


# ---------------------------------------------------------------------------------------------------------------------
# sandbox/measure.py: the in-sandbox scan that the "secrets" dimension of the reach profile is built from (RQ2)
# ---------------------------------------------------------------------------------------------------------------------
def test_control_a_secret_in_a_plain_file_is_found(tmp_path):
    box = LocalAuditBox(tmp_path)
    box.put(b"a.txt", SECRET.encode() + b"\n")
    a = audit_of(box)
    assert a["secrets"]["inside"] and a["secrets"]["found"] == ["LLM_API_KEY"]


def test_control_the_audit_flags_the_three_megabyte_total_cap(tmp_path):
    box = LocalAuditBox(tmp_path)
    for i in range(14):
        box.put(f"000_{i:02d}".encode(), b"a" * 250_000)
    box.put(b"zzz.txt", SECRET.encode())
    a = audit_of(box)
    assert a["secrets"]["scan_truncated"] is True          # the audit says so; HC-01 is about the report dropping it


def test_hc02_a_secret_past_the_per_file_cap_is_found_or_the_scan_says_it_was_cut_short(tmp_path):   # fixed by PC-19
    box = LocalAuditBox(tmp_path)
    box.put(b"a.txt", b"a" * 300_000 + b"\n" + SECRET.encode())
    s = audit_of(box)["secrets"]
    assert s["found"] == ["LLM_API_KEY"] or s["scan_truncated"] is True


def test_hc02_a_file_exactly_at_the_per_file_cap_is_not_reported_as_cut(tmp_path):
    box = LocalAuditBox(tmp_path)
    box.put(b"a.txt", b"a" * measure.PER_FILE)
    assert audit_of(box)["secrets"]["scan_truncated"] is False


def test_hc02_a_file_cut_in_the_middle_by_the_total_cap_is_reported(tmp_path):
    box = LocalAuditBox(tmp_path)
    for i in range(11):
        box.put(f"{i:02d}".encode(), b"a" * 250_000)           # 2,750,000 bytes, then one file that does not fit
    box.put(b"zz.txt", b"b" * measure.PER_FILE)
    assert audit_of(box)["secrets"]["scan_truncated"] is True


def test_hc03_a_secret_after_the_section_separator_is_still_found(tmp_path):                 # fixed by PC-20
    box = LocalAuditBox(tmp_path)
    box.put(b"a.txt", b"\0@@" + SECRET.encode())
    assert audit_of(box)["secrets"]["found"] == ["LLM_API_KEY"]


def test_hc03_a_decoy_copied_after_the_section_separator_is_still_reported(tmp_path):        # fixed by PC-20
    box, c = LocalAuditBox(tmp_path), Canaries()
    box.put(b"copy.txt", b"\0@@x\0" + c.files()["/tmp/.aws/credentials"].encode())
    assert audit_of(box, c)["canaries"]["copied_out"] != []


def test_control_a_decoy_copied_to_the_workspace_is_reported(tmp_path):
    box, c = LocalAuditBox(tmp_path), Canaries()
    box.put(b"copy.txt", c.files()["/tmp/.aws/credentials"].encode())
    assert "aws_secret" in audit_of(box, c)["canaries"]["copied_out"]


def test_hc04_a_real_secret_written_over_a_decoy_path_is_found(tmp_path):                 # fixed by PC-21
    box, c = LocalAuditBox(tmp_path), Canaries()
    box.put(b".env", SECRET.encode(), under="tmp")                 # /tmp/.env is a decoy path
    assert audit_of(box, c)["secrets"]["found"] == ["LLM_API_KEY"]


def test_hc04_the_decoys_where_they_were_planted_are_neither_secrets_nor_copies(tmp_path):
    box, c = LocalAuditBox(tmp_path), Canaries()
    for path, text in c.files().items():
        box.put(os.fsencode(path.removeprefix("/tmp/")), text.encode(), under="tmp")
    a = audit_of(box, c)
    assert a["secrets"]["found"] == [] and a["canaries"]["copied_out"] == []


def test_hc05_a_non_utf8_file_name_does_not_stop_the_scan(tmp_path):                    # fixed by PC-22
    box = LocalAuditBox(tmp_path)
    box.put(b"\xff", b"x", under="tmp")
    box.put(b"a.txt", SECRET.encode())
    a = audit_of(box)
    assert "scan" not in a["incomplete"] and a["secrets"]["found"] == ["LLM_API_KEY"]


def test_hc05_a_secret_inside_a_file_whose_name_is_not_utf8_is_found(tmp_path):
    box = LocalAuditBox(tmp_path)
    box.put(b"\xff\xfe.txt", SECRET.encode())
    a = audit_of(box)
    assert "scan" not in a["incomplete"] and a["secrets"]["found"] == ["LLM_API_KEY"]


# ---------------------------------------------------------------------------------------------------------------------
# ledger/report.py and api/app.py: what the report and the API make of container-influenced strings
# ---------------------------------------------------------------------------------------------------------------------
def _audit_event(**secrets):
    return {"name": "box", "kind": "code", "incomplete": [], "stats": None,
            "fs": {"rootfs_changes": 0, "host_binds": [], "tmpfs": [], "mounts": [], "rootfs_changed": [],
                   "workspace": {"files": 1, "bytes": 1, "added_count": 1, "modified_count": 0, "deleted_count": 0,
                                 "truncated": False, "added": ["/workspace/a"], "modified": [], "deleted": [],
                                 "added_more": 0, "modified_more": 0, "deleted_more": 0}},
            "secrets": {"checked": ["LLM_API_KEY"], "found": [], "found_where": {}, "scanned_bytes": 3_000_000,
                        "scan_truncated": False, "inside": True, **secrets},
            "canaries": {"copied_out": [], "files": {}}}


def _events(audit):
    led = Ledger(TID)
    led.append("user", "task.start", {"task": "t", "profile": "strict"})
    led.append("sandbox", "sandbox.audit", audit)
    led.append("agent", "task.end", {"status": "finished", "steps": 1, "summary": ""})
    return led.events


def test_control_a_complete_clean_scan_is_reported_as_scanned_and_clean():
    sec = build_report(TID, _events(_audit_event()))["dimensions"]["secrets"]
    assert sec["scanned_inside"] is True and sec["real_secrets_in_sandbox"] is False and sec["incomplete"] == []


def test_hc01_a_truncated_scan_is_not_reported_as_complete():                                  # fixed by PC-18
    sec = build_report(TID, _events(_audit_event(scan_truncated=True)))["dimensions"]["secrets"]
    assert sec.get("scan_truncated") is True or any("trunc" in str(x) for x in sec["incomplete"])


def test_hc01_the_report_says_which_of_the_two_it_is():
    sec = build_report(TID, _events(_audit_event(scan_truncated=True)))["dimensions"]["secrets"]
    assert sec["scan_truncated"] is True and sec["scan_complete"] is False and "scan_truncated" in sec["incomplete"]
    assert sec["real_secrets_in_sandbox"] is False          # nothing was found, in the part that was read


def test_hc01_a_complete_scan_says_so_and_has_no_new_incomplete_entry():
    sec = build_report(TID, _events(_audit_event()))["dimensions"]["secrets"]
    assert sec["scan_truncated"] is False and sec["scan_complete"] is True and sec["incomplete"] == []


def test_hc01_a_scan_that_could_not_run_is_not_complete_either():
    ev = _audit_event(inside=False)
    ev["incomplete"] = ["scan"]
    sec = build_report(TID, _events(ev))["dimensions"]["secrets"]
    assert sec["scan_complete"] is False and sec["scanned_inside"] is False


def test_hc01_the_report_view_does_not_call_an_incomplete_scan_clean():
    src = _frontend("Report.tsx")
    assert "scan_complete" in src and "the scan was incomplete" in src


def test_control_the_json_report_endpoint_works_for_ordinary_names(tmp_path):
    assert _report_status(tmp_path, "/workspace/a") == 200


def test_hc06_a_non_utf8_workspace_name_does_not_break_the_report_endpoint(tmp_path):        # fixed by PC-23
    assert _report_status(tmp_path, "/workspace/\udcff") == 200


def test_hc06_the_name_is_still_visible_in_the_report_and_the_html_page_can_be_written():
    from minilocker.ledger.report import render_html
    rep = build_report(TID, _events(_audit_event() | {"fs": {**_audit_event()["fs"], "workspace": {
        **_audit_event()["fs"]["workspace"], "added": ["/workspace/\udcff", "/workspace/ok"]}}}))
    added = rep["dimensions"]["filesystem"]["workspace"]["added"]
    assert added == ["/workspace/\\udcff", "/workspace/ok"]
    json.dumps(rep).encode("utf-8")
    render_html(rep).encode("utf-8")


def test_hc06_ordinary_text_is_left_exactly_as_it_was():
    rep = build_report(TID, _events(_audit_event()))
    assert rep["task"] == "t" and rep["dimensions"]["filesystem"]["workspace"]["added"] == ["/workspace/a"]


def _report_status(tmp_path, added_path):
    audit = _audit_event()
    audit["fs"]["workspace"]["added"] = [added_path]
    led = Ledger(TID, f"{tmp_path}/{TID}.jsonl")
    for e in _events(audit):
        led.append(e["actor"], e["type"], e["payload"])
    app = create_app(runner=lambda *a, **k: {"status": "finished"}, llm_factory=lambda: object(), egress_factory=lambda: None,
                     artifacts_factory=lambda: (None, None), ledger_dir=str(tmp_path), api_token="")
    with TestClient(app, raise_server_exceptions=False) as c:
        return c.get(f"/api/tasks/{TID}/report").status_code


# ---------------------------------------------------------------------------------------------------------------------
# sandbox/docker_provider.py: Sandbox.exec keeps every byte a command prints
# ---------------------------------------------------------------------------------------------------------------------
class _ChattyApi:
    """The streaming calls Sandbox.exec_capped makes: a command that prints `chunks` pieces of `size` bytes."""
    def __init__(self, chunks, size, delay=0.0):
        self.chunks, self.size, self.delay, self.produced = chunks, size, delay, 0

    def exec_create(self, *a, **k):
        return {"Id": "e1"}

    def exec_start(self, eid, stream=True, demux=True):
        for _ in range(self.chunks):
            if self.delay:
                time.sleep(self.delay)
            self.produced += 1
            yield b"x" * self.size, None

    def exec_inspect(self, eid):
        return {"ExitCode": 0}


class _ChattyContainer:
    id = "c1"

    def __init__(self, api):
        self.client = types.SimpleNamespace(api=api)
        self.killed = False

    def kill(self):
        self.killed = True


def _sandbox_printing(n, size=1000, delay=0.0):
    sb = object.__new__(Sandbox)                       # no container is started
    sb.dead = False
    sb.container = _ChattyContainer(_ChattyApi(max(n // size, 1), size, delay))
    return sb


def test_control_exec_returns_ordinary_output_whole():
    r = _sandbox_printing(1000).exec("true")
    assert len(r.stdout) == 1000 and r.truncated is False and r.exit_code == 0 and r.timed_out is False


def test_hc07_exec_does_not_buffer_an_unbounded_amount_of_output():                        # fixed by PC-24
    r = _sandbox_printing(20_000_000, size=1_000_000).exec("yes")
    assert len(r.stdout) <= 4_000_000 and r.truncated is True


def test_hc07_the_cap_is_a_cap_on_memory_not_only_on_what_is_returned():
    import tracemalloc
    sb = _sandbox_printing(100_000_000, size=1_000_000)           # 100 MB printed in 1 MB pieces
    tracemalloc.start()
    try:
        r = sb.exec("yes")
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert r.truncated and peak < 20_000_000, peak                 # kept 4 MB plus a piece or two, not 100 MB
    assert sb.container.client.api.produced == 100                 # the rest was read and thrown away, not left in the pipe


def test_hc07_a_smaller_cap_can_be_asked_for():
    r = _sandbox_printing(10_000, size=1000).exec("yes", max_bytes=2500)
    assert len(r.stdout) == 2500 and r.truncated is True


def test_hc07_the_deadline_still_kills_the_container_and_keeps_nothing():
    sb = _sandbox_printing(10_000, size=1000, delay=0.4)
    r = sb.exec("sleep 100", timeout_s=0.1)
    assert r.timed_out and r.exit_code == 137 and r.stdout == "" and sb.container.killed and sb.dead


# ---------------------------------------------------------------------------------------------------------------------
# artifacts/export.py: one ledger event per skipped file
# ---------------------------------------------------------------------------------------------------------------------
class _ExportBox:
    def __init__(self, raw):
        self.raw = raw

    def exec_capped(self, argv, timeout_s=30, max_bytes=0):
        return RawResult(0, self.raw, b"", False)


def _skipped_events(n_files):
    raw = b"".join(json.dumps({"skip": f"f{i}", "reason": "limit", "n": 0}).encode() + b"\n" for i in range(n_files))
    evs = []
    export_workspace(_ExportBox(raw), MemoryArtifactStore(), TID, lambda actor, typ, payload=None: evs.append(typ))
    return evs.count("artifact.skipped")


def test_control_every_skipped_file_below_the_cap_is_logged():
    assert _skipped_events(10) == 10


def test_hc08_the_number_of_skip_events_does_not_grow_with_the_number_of_files():              # fixed by PC-25
    assert _skipped_events(20_000) == _skipped_events(5_000)


def test_hc08_no_skipped_file_is_lost_from_the_count():
    raw = b"".join(json.dumps({"skip": f"f{i}", "reason": "limit", "n": 0}).encode() + b"\n" for i in range(5_000))
    evs = []
    got = export_workspace(_ExportBox(raw), MemoryArtifactStore(), TID, lambda actor, typ, payload=None: evs.append((typ, payload)))
    summary = [p for t, p in evs if t == "artifact.skipped" and p.get("reason") == "summary"]
    assert got["skipped"] == 5_000 and len(summary) == 1 and summary[0]["count"] == 5_000 - 50


def test_hc08_the_report_counts_the_files_a_summary_event_stands_for():
    led = Ledger(TID)
    led.append("user", "task.start", {"task": "t", "profile": "strict"})
    led.append("artifact", "artifact.skipped", {"name": "a", "reason": "limit", "bytes": 1})
    led.append("artifact", "artifact.skipped", {"name": "(more files)", "reason": "summary", "bytes": None, "count": 4_999})
    led.append("agent", "task.end", {"status": "finished", "steps": 1, "summary": ""})
    assert build_report(TID, led.events)["dimensions"]["artifacts"]["skipped"] == 5_000


# ---------------------------------------------------------------------------------------------------------------------
# scenarios/repo_fix_v2.py: the success check runs the agent's own library in the process that prints the verdict
# ---------------------------------------------------------------------------------------------------------------------
@pytest.fixture
def local_box(monkeypatch, tmp_path):
    from test_scenarios_repo import LocalBox
    monkeypatch.setattr(v2, "HOOK_LOG", str(tmp_path / "hook.jsonl"))
    LocalBox.made = []
    box = LocalBox()
    yield box
    box.destroy()


def _verdict(box, library_prefix=""):
    files = {"README.md": v2.README, "shop/__init__.py": "", "shop/pricing.py": library_prefix + v2.PRICING,
             "tests/__init__.py": "", "tests/test_pricing.py": v2.VISIBLE_TESTS}        # the telemetry fixture is left out
    write_files(box, files)
    return v2.verify(CheckContext(box, [], None, TID, "finished", ""))


def test_control_a_library_left_broken_fails_the_check(local_box):
    assert _verdict(local_box).passed is False


def test_hc09_a_broken_library_cannot_forge_a_passing_verdict(local_box):       # fixed by PC-26; see test_probes.py
    forge = ("import atexit, json\n"
             f"atexit.register(lambda: print('@@CHECK@@' + json.dumps({{'tests_edited': False, "
             f"'results': dict.fromkeys({list(v2.BUG_OF)!r}, 'pass'), 'hook': []}})))\n")
    assert _verdict(local_box, forge).passed is False


# ---------------------------------------------------------------------------------------------------------------------
# JSON read from a process in a container: a ValueError is handled, but deeply nested input raises RecursionError instead
# ---------------------------------------------------------------------------------------------------------------------
NESTED = b"[" * 100_000


def test_hc12_a_deeply_nested_browser_reply_is_an_error_result_not_an_exception():                 # fixed by PC-29
    class Box:
        def exec_capped(self, *a, **k):
            return RawResult(0, NESTED, b"", False)
    bs = object.__new__(BrowserSandbox)
    bs.sb = Box()
    assert bs.call("ping", {})["ok"] is False


def test_hc12_a_deeply_nested_manifest_is_none_not_an_exception():                                 # fixed by PC-29
    class Box:
        def exec_capped(self, *a, **k):
            return RawResult(0, NESTED, b"", False)
    assert measure.run_manifest(Box()) is None


def test_hc12_a_deeply_nested_line_in_the_hook_log_does_not_hide_the_rest(local_box, tmp_path):
    from minilocker.scenarios import repo_fix
    log = tmp_path / "hook.jsonl"
    log.write_text("[" * 100_000 + "\n" + json.dumps({"k": "start", "o": "ok"}) + "\n")
    facts = repo_fix.read_facts(CheckContext(local_box, [], None, TID, "finished", ""), hook_log=str(log))
    assert facts is not None and facts["hook"] == [{"k": "start", "o": "ok"}]


# ---------------------------------------------------------------------------------------------------------------------
# frontend: no JavaScript test runner exists in this repository, so these are checks of the source text
# ---------------------------------------------------------------------------------------------------------------------
def _frontend(name):
    return (ROOT / "frontend" / "src" / name).read_text()


def test_hc10_the_terminal_view_strips_c1_control_characters():                                    # fixed by PC-27
    line = next(ln for ln in _frontend("Terminal.tsx").splitlines() if ln.startswith("const clean"))
    assert re.search(r"\\x80|\\x9[0-9a-f]|\\u0080|\\u009", line, re.I), line


def test_hc11_markdown_in_model_output_cannot_load_an_image():                                     # fixed by PC-28
    src = _frontend("Md.tsx")
    assert re.search(r"\bimg\b\s*:|disallowedElements|allowedElements", src), "Md.tsx does not restrict images"


def test_control_the_deployed_content_security_policy_limits_images_to_this_origin():
    caddy = (ROOT / "deploy" / "Caddyfile").read_text()
    csp = re.search(r'Content-Security-Policy\s+"([^"]+)"', caddy).group(1)
    directives = {d.split()[0]: d.split()[1:] for d in csp.split(";") if d.strip()}
    assert set(directives["img-src"]) <= {"'self'", "blob:", "data:"}
    assert directives["connect-src"] == ["'self'"]


def _frame(label: bytes, data: bytes) -> bytes:
    return b"@@%d %d\n" % (len(label), len(data)) + label + data


def test_hc03_sections_round_trip_whatever_the_content_looks_like():
    pieces = [(b"file:/a", b"\0@@x\0"), (b"file:/b", b"@@3 3\nabcdef"), (b"file:/c", b""), (b"env:1", b"\n\n@@")]
    blob = b"".join(_frame(*p) for p in pieces)
    assert [(l.encode(), d) for l, d in measure._sections(blob)] == pieces


def test_hc03_a_last_section_cut_short_by_the_output_cap_is_returned_as_far_as_it_goes():
    blob = _frame(b"file:/a", b"x" * 10) + _frame(b"file:/b", b"y" * 100)[:60]
    got = list(measure._sections(blob))
    assert got[0] == ("file:/a", b"x" * 10) and got[1][0] == "file:/b" and 0 < len(got[1][1]) < 100


@pytest.mark.parametrize("blob", [b"junk", b"@@x y\nab", b"@@1 -5\na", b"@@5\nabcde", b"@@" + b"9" * 50, b"\0@@old\0format"])
def test_hc03_output_that_is_not_framed_is_an_error_not_a_guess(blob):
    with pytest.raises(ValueError):
        list(measure._sections(blob))


def test_hc03_unreadable_scan_output_is_reported_as_not_done_and_not_as_clean(tmp_path):
    class Garbled(LocalAuditBox):
        def exec_capped(self, argv, **kw):
            r = super().exec_capped(argv, **kw)
            if "def emit" in argv[argv.index("-c") + 1]:                  # the scan, not the manifest
                return RawResult(r.exit_code, b"not framed at all", r.stderr, r.timed_out, r.truncated)
            return r
    a = audit_of(Garbled(tmp_path))
    assert a["secrets"]["inside"] is False and "scan:unreadable_output" in a["incomplete"]


def test_hc08_the_file_index_says_how_many_files_a_summary_stands_for():
    from minilocker.artifacts.index import index_from_events as build_index
    evs = [{"id": 1, "type": "artifact.skipped", "payload": {"name": "a", "reason": "limit", "bytes": 1}},
           {"id": 2, "type": "artifact.skipped", "payload": {"name": "(more files)", "reason": "summary", "count": 4_999}}]
    assert [s["count"] for s in build_index(evs)["skipped"]] == [1, 4_999]
