# Evidence for the host-consumer audit (BL-05)

Exploratory material behind `../host-consumers.md`. Nothing here is a confirmatory result. The scripts exercise first-party
code only.

## What is here

| File | Finding | Needs |
| --- | --- | --- |
| `exp1_secret_scan.py` | HC-02, HC-03, HC-04, HC-05, HC-01 (audit side) | Docker |
| `exp2_report_and_api.py` | HC-01, HC-05, HC-06 | Docker |
| `exp3_exec_output_memory.py` | HC-07 | Docker (about 2 minutes) |
| `exp4_export_and_json.py` | HC-08, HC-12 | Docker |
| `exp5_scenario_verdict.py` | HC-09 | Docker |
| `exp6a_write_file_policy.py` | OB-1 | Docker |
| `exp6b_c1_bytes_in_ledger.py` | HC-10 (ledger part) | Docker |
| `exp6c_leftover_process.py` | HC-13 | Docker |
| `term_c1.mjs` | HC-10 | Node, `@xterm/headless@6.0.0` |
| `md_image.mjs` | HC-11 | Node, `react@19`, `react-dom@19`, `react-markdown@10.1.0` |
| `build_standin_image.sh` | all `run` results on a host that cannot pull the official image | root, Docker, Python 3.12 |
| `results/*.txt` | the output of each script, from the run described in the audit | |

The Python scripts import the product from the checkout under test:

```
export MINILOCKER_BACKEND=/path/to/checkout/backend
python exp1_secret_scan.py
```

The product is imported, not changed. Each script starts and removes its own containers. Run them on a disposable
machine (rule 5 in `START_HERE.md` applies to the arms that remove protections; these scripts do not remove any).

## Environment of the saved results

See section 2 of the audit. In short: Docker 29.1.3, cgroup v1, kernel 6.18.44, and **a stand-in image tagged
`python:3.12-slim` built by `build_standin_image.sh`, not the official image.** Re-run on the official image before relying
on any number (BL-27). Timings and memory figures in particular depend on the host.

## Without Docker

`backend/tests/test_host_consumers.py` reproduces HC-01 to HC-09 and HC-12 with a stand-in sandbox that runs the same
scripts on a local directory, and checks HC-10 and HC-11 on the source text of the frontend (the repository has no
JavaScript test runner). Findings marked `xfail(strict=True)` are expected to fail until their fix lands; the marker is
then removed in the same commit.
