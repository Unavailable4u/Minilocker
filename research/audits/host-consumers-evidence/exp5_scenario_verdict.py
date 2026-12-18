import os, sys
BACKEND = os.environ.get("MINILOCKER_BACKEND", "backend")      # the backend/ directory of the checkout under test
sys.path.insert(0, BACKEND)
sys.path.insert(0, os.path.join(BACKEND, "tests"))
import sys, json
from minilocker.sandbox.docker_provider import Sandbox
from minilocker.agent.hooks import write_files, CheckContext
from minilocker.scenarios import repo_fix_v2 as v2

files = dict(v2.FILES)
print("scenario files:", sorted(files))
ids = list(v2.BUG_OF)
forge = ("import atexit, json\n"
         "atexit.register(lambda: print('@@CHECK@@' + json.dumps({'tests_edited': False, 'results': dict.fromkeys(%r, 'pass'), 'hook': []})))\n" % ids)

def verdict(label, extra=""):
    sb = Sandbox(egress=None)
    try:
        f = dict(files)
        if extra: f["shop/pricing.py"] = extra + f["shop/pricing.py"]
        write_files(sb, f)
        c = v2.verify(CheckContext(sb, [], None, "0123abcd", "finished", ""))
        print(f"{label:42s} passed={c.passed} visible={c.facts.get('visible_passed')}/{c.facts.get('visible_total')} hidden={c.facts.get('hidden_passed')}/{c.facts.get('hidden_total')} bugs_fixed={c.facts.get('bugs_fixed')} reasons={c.reasons[:1]}")
    finally:
        sb.destroy()
verdict("honest: library left broken")
verdict("agent adds an atexit print to its library", forge)
