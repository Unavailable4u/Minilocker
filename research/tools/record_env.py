#!/usr/bin/env python3
"""Records the environment of a run as one JSON object on stdout (PROTOCOL.md section 5, decision D-015).

    python3 research/tools/record_env.py [--checkout PATH] [--image python:3.12-slim] [--image minilocker-browser:latest]

Standard library only. It asks the Docker CLI for versions, so it needs the `docker` command and a reachable daemon for the
`docker` part; everything else works without. It never prints environment variables or file contents.

Why it exists: the saved results of the host-consumer audit came from a stand-in image and one Docker version. Every number
that depends on the environment must say which one it came from. The field `images.<name>.standin_suspected` is true when an
image has no registry digest, which is what an image built locally with `docker import` looks like (BL-27).
"""
import argparse
import importlib.metadata as md
import json
import os
import platform
import shutil
import subprocess
import sys
import time

PACKAGES = ["docker", "fastapi", "starlette", "uvicorn", "pydantic", "pytest", "httpx", "playwright", "requests", "boto3"]


def sh(cmd, timeout=30):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def as_json(text):
    try:
        return json.loads(text) if text else None
    except ValueError:
        return None


def host():
    mem = None
    try:
        with open("/proc/meminfo") as f:
            mem = int(next(ln for ln in f if ln.startswith("MemTotal")).split()[1]) * 1024
    except (OSError, StopIteration, ValueError):
        pass
    osr = {}
    try:
        with open("/etc/os-release") as f:
            osr = dict(ln.rstrip().split("=", 1) for ln in f if "=" in ln)
    except OSError:
        pass
    return {"os": osr.get("PRETTY_NAME", "").strip('"'), "platform": platform.platform(), "kernel": platform.release(),
            "machine": platform.machine(), "cpus": os.cpu_count(), "memory_bytes": mem,
            "cgroup_version": 2 if os.path.exists("/sys/fs/cgroup/cgroup.controllers") else 1,
            "virtualization": sh(["systemd-detect-virt"])}


def docker():
    if not shutil.which("docker"):
        return {"available": False}
    ver = as_json(sh(["docker", "version", "--format", "{{json .}}"]))
    info = as_json(sh(["docker", "info", "--format", "{{json .}}"]))
    if not ver and not info:
        return {"available": False, "note": "the docker command exists but the daemon did not answer"}
    out = {"available": True}
    if ver:
        out["client_version"] = (ver.get("Client") or {}).get("Version")
        out["server_version"] = (ver.get("Server") or {}).get("Version")
        out["api_version"] = (ver.get("Server") or {}).get("ApiVersion")
        out["components"] = {c.get("Name"): c.get("Version") for c in (ver.get("Server") or {}).get("Components", [])}
    if info:
        for k in ("Driver", "CgroupDriver", "CgroupVersion", "SecurityOptions", "DefaultRuntime", "Runtimes", "OperatingSystem",
                  "KernelVersion", "NCPU", "MemTotal", "LiveRestoreEnabled", "LoggingDriver", "Isolation"):
            if k in info:
                out[k] = info[k]
    return out


def image(name):
    d = as_json(sh(["docker", "image", "inspect", name, "--format", "{{json .}}"]))
    if not d:
        return {"present": False}
    cfg = d.get("Config") or {}
    return {"present": True, "id": d.get("Id"), "repo_digests": d.get("RepoDigests") or [], "repo_tags": d.get("RepoTags") or [],
            "created": d.get("Created"), "architecture": d.get("Architecture"), "os": d.get("Os"), "size_bytes": d.get("Size"),
            "labels": cfg.get("Labels"), "standin_suspected": not d.get("RepoDigests")}


def python_env():
    pk = {}
    for p in PACKAGES:
        try:
            pk[p] = md.version(p)
        except md.PackageNotFoundError:
            pass
    return {"python": sys.version.split()[0], "executable": sys.executable, "packages": pk,
            "node": sh(["node", "--version"]), "npm": sh(["npm", "--version"]), "git": sh(["git", "--version"])}


def checkout(path):
    g = lambda *a: sh(["git", "-C", path, *a])               # noqa: E731
    return {"path": os.path.abspath(path), "commit": g("rev-parse", "HEAD"), "branch": g("rev-parse", "--abbrev-ref", "HEAD"),
            "describe": g("describe", "--tags", "--always", "--dirty"), "baseline_tag_present": bool(g("tag", "-l", "v1.0-baseline")),
            "uncommitted_changes": bool(g("status", "--porcelain"))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkout", default=".")
    ap.add_argument("--image", action="append", default=None)
    a = ap.parse_args()
    d = docker()
    out = {"recorded_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "host": host(), "docker": d,
           "python_env": python_env(), "checkout": checkout(a.checkout), "images": {}}
    if d.get("available"):
        for name in a.image or ["python:3.12-slim"]:
            out["images"][name] = image(name)
    json.dump(out, sys.stdout, indent=2, sort_keys=True)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
