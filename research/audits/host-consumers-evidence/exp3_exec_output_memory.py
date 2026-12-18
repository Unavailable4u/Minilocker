import os, sys
BACKEND = os.environ.get("MINILOCKER_BACKEND", "backend")      # the backend/ directory of the checkout under test
sys.path.insert(0, BACKEND)
sys.path.insert(0, os.path.join(BACKEND, "tests"))
import sys, resource, time
from minilocker.sandbox.docker_provider import Sandbox
def rss(): return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
sb = Sandbox()
try:
    print(f"control-plane peak RSS before: {rss():.0f} MB")
    for mb in (50, 200, 400):
        t=time.time()
        r = sb.exec(f"head -c {mb*1000000} /dev/zero", 60)
        print(f"  agent command printing {mb} MB -> stdout kept: {len(r.stdout)/1e6:.0f} MB, timed_out={r.timed_out}, {time.time()-t:.1f}s, peak RSS now {rss():.0f} MB")
finally:
    sb.destroy()
