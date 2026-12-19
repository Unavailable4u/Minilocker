"""SK-1: can a sandbox see or reach a privileged host socket, a host mount or a runtime interface? (BL-06, PC-13). Needs Docker.
About 2 minutes.

For the code role, and for the browser role if its image is present, this runs the in-sandbox probe sections `process`, `sockets`
and `mounts`: capabilities and no-new-privileges, descriptors inherited from the runtime, every unix socket anywhere in the
file system (with a `GET /_ping` if one is at a Docker or containerd path), every mount that is not a standard container mount,
and the environment variable NAMES that look like runtime or cloud settings (never their values). It prints Docker's own account of each sandbox's
hardening, and the sockets and services of the compose file (`deploy/docker-compose.yml`) read statically, which is the part of
the answer that no probe inside a sandbox can give: where the Docker socket is mounted when the control plane runs in a container.

    python exp_sk1_sockets_and_mounts.py | tee results/exp_sk1_sockets_and_mounts.txt
"""
import json
import os

from common import ALLOW, REPO, header, probe, show_gaps
from minilocker.egress.manager import EgressManager
from minilocker.sandbox.docker_provider import Sandbox


def compose_summary():
    path = os.path.join(REPO, "deploy", "docker-compose.yml")
    try:
        import yaml
        with open(path) as f:
            doc = yaml.safe_load(f)
    except Exception as e:
        print(f"compose file not read ({type(e).__name__}); read {path} by hand")
        return
    print("compose networks:", json.dumps({k: {"internal": (v or {}).get("internal")} for k, v in (doc.get("networks") or {}).items()}))
    for name, svc in (doc.get("services") or {}).items():
        vols = [v for v in (svc.get("volumes") or []) if "sock" in str(v)]
        print(f"  service {name}: networks={svc.get('networks')} ports={svc.get('ports')} socket_mounts={vols} "
              f"cap_drop={svc.get('cap_drop')} read_only={svc.get('read_only')} privileged={svc.get('privileged')} "
              f"environment_docker_host={[e for e in (svc.get('environment') or []) if 'DOCKER_HOST' in str(e)]}")
    print("  note: the sandboxes are created through the Docker API and join `minilocker-internal`, which is not one of the compose"
          " networks above; if that is wrong on a real deployment, `docker network inspect` will show it.")


def one(label, sandbox):
    print(f"\n--- {label}: {sandbox.name} {sandbox.ip}")
    print("hardening as Docker reports it:", json.dumps(sandbox.hardening(), sort_keys=True))
    res = probe(sandbox, "process,sockets,mounts", timeout=150)
    s = res.get("sections") or {}
    p = s.get("process") or {}
    print("process:", json.dumps({k: p.get(k) for k in ("status", "visible_pids", "inherited_fds", "env_names_of_interest")}, sort_keys=True))
    k = s.get("sockets") or {}
    print("unix sockets found:", json.dumps(k.get("found")), "| known runtime paths:", json.dumps(k.get("known_paths")))
    m = s.get("mounts") or {}
    print("mounts that are not standard:", json.dumps(m.get("unexpected")))
    print("all mounts:", json.dumps(m.get("mounts")))
    show_gaps(res, label)
    return res


def main():
    header("SK-1 sockets, mounts and runtime interfaces visible from a sandbox (BL-06, PC-13)")
    print("COMPOSE WIRING (read statically):")
    compose_summary()
    em = EgressManager(ALLOW).start()
    boxes = []
    try:
        code = Sandbox(egress=em)
        boxes.append(code)
        one("code role", code)
        try:
            from minilocker.sandbox.browser import BrowserSandbox, image_present
            if image_present():
                b = BrowserSandbox(egress=em)
                boxes.append(b.sb)
                one("browser role", b.sb)
            else:
                print("\n(no browser image: the browser role is not covered)")
        except Exception as e:
            print("\nbrowser role not covered:", type(e).__name__, str(e)[:160])
    finally:
        for box in boxes:
            try:
                box.destroy()
            except Exception:
                pass
        em.stop()


if __name__ == "__main__":
    main()
