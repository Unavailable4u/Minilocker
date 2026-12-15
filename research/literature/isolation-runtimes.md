# Isolation runtimes: Firecracker, gVisor, Kata

Four sources, one note, because RQ4 compares runtimes. **Numbers from the 2019 and 2020 papers are not current
measurements and must not be presented as such;** RQ4 re-measures them.

## Firecracker (NSDI 2020)
- **Reference:** Agache, Brooker, Florescu, Iordache, Liguori, Neugebauer, Piwonka, Popa. *Firecracker: Lightweight
  Virtualization for Serverless Applications.* USENIX NSDI 2020 (pp. 419 to 434 per the SideKernel reference list).
  Key: `firecracker`. Status: summarized from the full PDF.
- Containers share the host kernel and rely on kernel mechanisms; seccomp-bpf is the most important isolation
  boundary (section 2.1.1). A microVM instead treats the guest kernel as untrusted behind KVM and a small VMM
  (Figure 1).
- Firecracker is about 50k lines of Rust, 96% fewer than QEMU (over 1.4 million lines) (section 2.1.3). A "jailer"
  places the VMM in a chroot, pid and network namespaces with dropped privileges and a seccomp profile of 24 syscalls
  and 30 ioctls (3.4.1).
- Their measurements (EC2 m5d.metal, Firecracker v0.20.0): boots to application code in as little as 150 ms with a
  production kernel, about 3 MB memory overhead per VM, block I/O and network throughput clearly below native
  (section 5; for example about 15 Gb/s against 44 Gb/s loopback via a tap interface).
- Statement of the trust model: "all components assuming that code running inside the MicroVM is untrusted" (4.1.2).

## gVisor: The True Cost of Containing (HotCloud 2019)
- **Reference:** Young, Zhu, Caraza-Harter, Arpaci-Dusseau, Arpaci-Dusseau. HotCloud 2019. Key: `gvisor19`. Status:
  summarized from the full PDF.
- Sentry (user-space kernel) exposes 211 of 319 Linux syscalls to the app and uses 55 unique host syscalls, filtered by
  seccomp; file opens go through a Gofer process (section 2).
- Microbenchmarks vs runc: simple syscalls at least 2.2x slower, file open and close on an external tmpfs 216x slower,
  small reads 11x slower, large downloads 2.8x slower, allocation rate about 40% of native, Python imports 2 to 4x
  slower on an external mount (sections 3.2 to 3.6). Container create and destroy was similar to runc (3.1).
- Setup: Ubuntu 16.04, Docker 18.09.3, 2019 gVisor with ptrace and KVM platforms.
- **Methodology to reuse:** lifecycle, syscall, memory, network, storage and Python-import microbenchmarks. The Python
  import test is relevant because agents install packages and run tests.

## gVisor documentation (repository, commit c23905f, 2026-12-14)
- `g3doc/architecture_guide/security.md` explains the security model and `platforms.md` the platforms.
- `systrap` replaced `ptrace` as the default platform in mid-2023, so the 2019 ptrace figures describe a mode that is
  no longer the default. KVM is recommended on bare metal; systrap is often better when nested in a VM.
- `runsc` is a drop-in OCI runtime for Docker, so it can be selected per sandbox.

## Kata Containers documentation (repository, commit 5512451, 2026-12-14)
- Each container runs in its own hardware-isolated VM with its own kernel (`docs/Limitations.md`).
- `docs/hypervisors.md` lists Cloud Hypervisor, Firecracker, QEMU and Dragonball as supported hypervisors.
- `docs/Limitations.md` documents behaviors that differ from runc, so some Docker features will not work unchanged.

## Use in our plan
RQ4 compares runc (the baseline), runsc (gVisor) and Kata (with one named hypervisor) on attack outcomes *and* on
overhead, re-measuring the gVisor-paper categories on current versions. Record exact versions. Verify that the
MiniLocker hardening flags (read-only root, dropped capabilities, internal network, resource limits) map onto each
runtime before comparing; where they do not, say so.
