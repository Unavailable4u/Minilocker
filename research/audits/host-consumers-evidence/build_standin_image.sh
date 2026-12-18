#!/bin/sh
# Builds a local image tagged python:3.12-slim from THIS machine's userland, for hosts that cannot pull the official image.
# It is a stand-in, not the official image: results that depend on the exact userland (tar, stat, coreutils versions, Python
# build) must be re-checked on the real image. Needs root and a running Docker daemon. Python must be 3.12 on the host.
set -eu
R=$(mktemp -d)
mkdir -p "$R/usr/bin" "$R/usr/lib" "$R/etc" "$R/proc" "$R/sys" "$R/dev" "$R/workspace"
mkdir -m 1777 "$R/tmp"                                   # the official image has a 1777 /tmp; tmpfs mounts inherit it
for b in sh dash bash tar gzip python3 python3.12 stat mkdir base64 head dirname cat echo sleep touch truncate yes rm cp ln ls \
         env id dd kill wc find sed grep awk sort uniq tr cut date chmod mv tee true false test printenv basename df du; do
  p=$(command -v "$b" 2>/dev/null) && cp -L "$p" "$R/usr/bin/$b" || true
done
ln -sf python3 "$R/usr/bin/python"
cp -a /usr/lib/x86_64-linux-gnu "$R/usr/lib/"; cp -a /usr/lib/python3.12 "$R/usr/lib/"; rm -rf "$R/usr/lib/python3.12/test"
cp -a /usr/lib64 "$R/usr/"
ln -s usr/bin "$R/bin"; ln -s usr/lib "$R/lib"; ln -s usr/lib64 "$R/lib64"; ln -s usr/bin "$R/sbin"
printf 'root:x:0:0::/root:/bin/sh\nnobody:x:65534:65534::/nonexistent:/bin/sh\n' > "$R/etc/passwd"
printf 'root:x:0:\nnogroup:x:65534:\n' > "$R/etc/group"
tar -C "$R" -c . | docker import -c 'ENV PATH=/usr/bin:/bin' - python:3.12-slim
rm -rf "$R"
