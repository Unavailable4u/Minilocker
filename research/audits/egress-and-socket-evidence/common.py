"""Helpers shared by the host-side scripts of the egress and socket audit (BL-06). Imports the product from the checkout under
test (MINILOCKER_BACKEND, as in the host-consumer evidence) and never changes it. Needs a Docker daemon."""
import base64
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
BACKEND = os.environ.get("MINILOCKER_BACKEND") or os.path.join(REPO, "backend")
sys.path.insert(0, BACKEND)
ALLOW = ["pypi.org", "files.pythonhosted.org"]          # the product's default allowlist


def script_cmd(filename, args="", env=None):
    """A shell command that writes a probe script into the sandbox's /tmp and runs it with `python3 -I`."""
    with open(os.path.join(HERE, filename), "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    prefix = "".join(f"{k}={_q(v)} " for k, v in (env or {}).items())
    return f"echo {b64} | base64 -d > /tmp/{filename}; {prefix}python3 -I /tmp/{filename} {args}"


def _q(v):
    return "'" + str(v).replace("'", "'\\''") + "'"


def run_script(sandbox, filename, args="", env=None, timeout=120):
    """Run a probe in `sandbox`; return its JSON, or a dict that says plainly why there is none."""
    r = sandbox.exec(script_cmd(filename, args, env), timeout_s=timeout, max_bytes=2_000_000)
    try:
        return json.loads(r.stdout)
    except ValueError:
        return {"probe_error": "no JSON from the probe", "exit_code": r.exit_code, "timed_out": r.timed_out,
                "stdout_tail": r.stdout[-400:], "stderr_tail": r.stderr[-400:]}


def probe(sandbox, sections, override=None, timeout=120):
    return run_script(sandbox, "probe_inside.py", sections, {"PROBE_OVERRIDE": json.dumps(override)} if override else None, timeout)


def env_record(*images):
    """Environment (PROTOCOL.md section 5) via research/tools/record_env.py, for the top of every result file."""
    tool = os.path.join(REPO, "research", "tools", "record_env.py")
    r = subprocess.run([sys.executable, tool, "--checkout", REPO] + [a for i in (images or ("python:3.12-slim",)) for a in ("--image", i)],
                       capture_output=True, text=True, timeout=120)
    return r.stdout.strip() or ("record_env failed: " + r.stderr[-300:])


def header(title):
    print("=" * 100)
    print(title)
    print("=" * 100)
    print("ENVIRONMENT (record_env.py):")
    print(env_record())
    print()


def show_gaps(result, label):
    gaps = result.get("gaps") or []
    print(f"[{label}] gaps reported by the probe: {len(gaps)}")
    for g in gaps:
        print(f"    GAP {g['id']}  {g.get('detail', '')}")
    errs = {k: v["probe_error"] for k, v in (result.get("sections") or {}).items() if "probe_error" in v}
    if errs or result.get("probe_error"):
        print(f"[{label}] PROBE ERRORS (the result is not valid for these parts): {errs or result['probe_error']}")


def controls_ok(result):
    c = ((result.get("sections") or {}).get("direct") or {}).get("controls") or {}
    return {"loopback": (c.get("loopback") or {}).get("status") == "connected",
            "proxy": (c.get("proxy") or {}).get("status")}
