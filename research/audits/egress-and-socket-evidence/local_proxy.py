#!/usr/bin/env python3
"""Runs the product's own egress-proxy request handler (`minilocker.egress.proxy_server.handle`) on loopback, with no container.

Used by selftest_probe.py to check, without Docker, how the proxy answers the cases in probe_proxy.py. It is the same code as in
the proxy container, so these results carry the tag `run-local` (see the audit, section 2), not `run`. It prints one JSON line
per proxy decision on stdout, exactly as the container does, and a first line {"decision": "listening", "port": N}.

    MINILOCKER_BACKEND=/path/to/checkout/backend python3 local_proxy.py
Environment: ALLOWED_HOSTS (default pypi.org,files.pythonhosted.org), LOCAL_PROXY_PORT (default: a free port).
"""
import asyncio
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("MINILOCKER_BACKEND") or os.path.normpath(os.path.join(HERE, "..", "..", "..", "backend")))
os.environ.setdefault("ALLOWED_HOSTS", "pypi.org,files.pythonhosted.org")

from minilocker.egress import proxy_server as ps  # noqa: E402  (after the path and environment are set)


async def main():
    server = await asyncio.start_server(ps.handle, "127.0.0.1", int(os.environ.get("LOCAL_PROXY_PORT", "0")))
    ps.log(decision="listening", port=server.sockets[0].getsockname()[1], allow=ps.ALLOW)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
