#!/usr/bin/env bash
# Environment baseline (BL-08, experiment E-000) and re-run of the host-consumer evidence (BL-27), on ONE disposable machine.
#
#   BASELINE_LABEL=vm1-docker-<version>-official research/tools/run_baseline.sh
#
# Run it once per machine; BL-27 asks for the official python:3.12-slim image and a SECOND Docker version, so that is two
# machines (or one machine re-installed) and two labels. It runs the steps one after another, never at the same time
# (audit egress-and-socket.md R-5: a second EgressManager removes the first one's proxy). It records every version, runs each step
# with a time limit, keeps going after a failed step, and writes everything under
#   research/experiments/exploratory/E-000-runs/<label>/        (refuses to overwrite: use a new label to run again)
#
# DISPOSABLE MACHINE ONLY. The attack suite runs a fork bomb and a 512 MB allocation, the probes open connections and send
# DNS and ICMP to public resolvers, and the script removes containers named minilocker-*. No real secrets on the machine; if
# scenarios are run, use an API key with a spend limit.
#
# Environment variables (all optional except the label):
#   BASELINE_LABEL        required; letters, digits, . _ -
#   BASELINE_STEPS        comma list, default env,image,evidence,egress,tests,attacks,scenarios
#   BASELINE_PULL         1 (default) pulls python:3.12-slim; 0 uses what is there
#   BASELINE_ALLOW_STANDIN  1 to continue when python:3.12-slim has no registry digest (a stand-in): the run then says so
#   BASELINE_EXP6C_RUNS   runs of exp6c_leftover_process (default 6, as in the audit: its outcome is a race)
#   BASELINE_SCENARIOS    comma list of scenarios to run, e.g. fix_repo,fix_repo_v2. NOT set by default: the model, endpoint
#                         and number of runs are the authors' decision (see E-000 section 2); without them scenarios are skipped
#                         and the skip is recorded
#   BASELINE_RUNS         runs per scenario (required with BASELINE_SCENARIOS)
#   LLM_BASE_URL, LLM_MODEL, LLM_API_KEY   required for scenarios; the key is never written to the output
#   BASELINE_FORCE        1 to continue although containers named minilocker-* already exist (they will be removed)
set -u

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
say() { printf '%s\n' "$*" >&2; }
die() { say "ERROR: $*"; exit 2; }

LABEL="${BASELINE_LABEL:-}"
[ -n "$LABEL" ] || die "set BASELINE_LABEL, for example vm1-docker-<version>-official"
case "$LABEL" in *[!A-Za-z0-9._-]*) die "BASELINE_LABEL may contain only letters, digits and . _ -";; esac
command -v docker >/dev/null 2>&1 || die "the docker command was not found"
docker info >/dev/null 2>&1 || die "the Docker daemon does not answer"
python3 -c "import docker, pytest" 2>/dev/null || die "python3 needs the packages in backend/requirements.txt plus pytest (pip install -r backend/requirements.txt pytest)"

OUT="${BASELINE_OUT:-$REPO/research/experiments/exploratory/E-000-runs/$LABEL}"
[ -e "$OUT" ] && die "$OUT already exists; results are never overwritten, use a new BASELINE_LABEL"

left="$(docker ps -a --filter name=minilocker- --format '{{.Names}}' | tr '\n' ' ')"
if [ -n "$left" ] && [ "${BASELINE_FORCE:-0}" != 1 ]; then
  die "containers named minilocker-* exist ($left): a running API, or leftovers of an interrupted run. Stop them, or set BASELINE_FORCE=1 to remove them"
fi
[ -z "$left" ] || docker rm -f $left >/dev/null 2>&1

STEPS=",${BASELINE_STEPS:-env,image,evidence,egress,tests,attacks,scenarios},"
want() { case "$STEPS" in *",$1,"*) return 0;; *) return 1;; esac; }
mkdir -p "$OUT/evidence" "$OUT/egress" "$OUT/tests"
export MINILOCKER_BACKEND="$REPO/backend"
TSV="$OUT/steps.tsv"
printf 'step\tstart_utc\tend_utc\texit\tnote\n' >"$TSV"
note() { printf '%s\t-\t-\t-\t%s\n' "$1" "$2" >>"$TSV"; say "[$1] $2"; }

sweep() {   # containers a step left behind are recorded, then removed
  local l; l="$(docker ps -a --filter name=minilocker- --format '{{.Names}}' | tr '\n' ' ')"
  if [ -n "$l" ]; then
    printf '%s\tleft behind: %s\n' "$1" "$l" >>"$OUT/leftovers.txt"
    docker rm -f $l >/dev/null 2>&1
  fi
}
run_step() {   # run_step NAME SECONDS OUTFILE COMMAND...   (the command's stdout and stderr go to OUTFILE)
  local name="$1" limit="$2" outf="$3" s e rc; shift 3
  s="$(date -u +%FT%TZ)"; say "[$name] start"
  timeout "$limit" "$@" >"$outf" 2>&1; rc=$?
  e="$(date -u +%FT%TZ)"
  printf '%s\t%s\t%s\t%s\t%s\n' "$name" "$s" "$e" "$rc" "$([ "$rc" = 124 ] && echo 'timed out')" >>"$TSV"
  say "[$name] exit $rc"
  sweep "$name"
}

# ---- image ---------------------------------------------------------------------------------------------------------
if want image; then
  if [ "${BASELINE_PULL:-1}" = 1 ]; then run_step image-pull 600 "$OUT/image-pull.txt" docker pull python:3.12-slim; fi
fi
digests="$(docker image inspect python:3.12-slim --format '{{join .RepoDigests ","}}' 2>/dev/null)"
if [ -z "$digests" ]; then
  [ "${BASELINE_ALLOW_STANDIN:-0}" = 1 ] || die "python:3.12-slim has no registry digest: it is a stand-in or a local build, not the official image (BL-27). Pull it, or set BASELINE_ALLOW_STANDIN=1 and the record will say so"
  note image "STAND-IN IMAGE: python:3.12-slim has no registry digest; this run does not satisfy BL-27"
fi

# ---- environment ---------------------------------------------------------------------------------------------------
if want env; then
  run_step env 120 "$OUT/env.json" python3 "$HERE/record_env.py" --checkout "$REPO" --image python:3.12-slim \
    --image "${MINILOCKER_BROWSER_IMAGE:-minilocker-browser:latest}"
fi

# ---- BL-27: the host-consumer evidence, same scripts as the audit ------------------------------------------------------
if want evidence; then
  ev="$REPO/research/audits/host-consumers-evidence"
  for f in exp1_secret_scan exp2_report_and_api exp3_exec_output_memory exp4_export_and_json exp5_scenario_verdict \
           exp6a_write_file_policy exp6b_c1_bytes_in_ledger; do
    run_step "evidence-$f" 1200 "$OUT/evidence/$f.txt" bash -c "cd '$ev' && python3 $f.py"
  done
  n="${BASELINE_EXP6C_RUNS:-6}"; : >"$OUT/evidence/exp6c_leftover_process.txt"
  for i in $(seq 1 "$n"); do
    printf '# Run %s:\n' "$i" >>"$OUT/evidence/exp6c_leftover_process.txt"
    run_step "evidence-exp6c-run$i" 600 "$OUT/evidence/exp6c-run$i.tmp" bash -c "cd '$ev' && python3 exp6c_leftover_process.py"
    cat "$OUT/evidence/exp6c-run$i.tmp" >>"$OUT/evidence/exp6c_leftover_process.txt"; rm -f "$OUT/evidence/exp6c-run$i.tmp"
  done
  python3 "$HERE/compare_results.py" "$ev/results" "$OUT/evidence" >"$OUT/evidence-compare.txt" 2>&1
  note evidence-compare "written to evidence-compare.txt: read it, then say in host-consumers.md section 2 which numbers moved"
fi

# ---- BL-06: the egress and socket audit (run results for egress-and-socket.md) ----------------------------------------------
if want egress; then
  eg="$REPO/research/audits/egress-and-socket-evidence"
  run_step egress-selftest 300 "$OUT/egress/selftest_probe.txt" bash -c "cd '$eg' && python3 selftest_probe.py"
  for f in exp_eg1_direct_routes exp_eg2_cross_sandbox exp_eg3_proxy_requests exp_sk1_sockets_and_mounts; do
    run_step "egress-$f" 900 "$OUT/egress/$f.txt" bash -c "cd '$eg' && python3 $f.py"
  done
fi

# ---- product tests, the harness tests, the attack suite --------------------------------------------------------------------
if want tests; then
  run_step tests-backend 3600 "$OUT/tests/backend.txt" bash -c \
    "cd '$REPO/backend' && python3 -m pytest -q -m 'not attacks' -p no:cacheprovider --junitxml='$OUT/tests/backend.junit.xml'"
  run_step tests-eval 600 "$OUT/tests/eval.txt" bash -c "cd '$REPO/eval' && python3 -m pytest -q -p no:cacheprovider"
fi
if want attacks; then
  run_step attacks 3600 "$OUT/tests/attacks.txt" bash -c \
    "cd '$REPO/backend' && python3 -m pytest -q -m attacks -p no:cacheprovider --junitxml='$OUT/tests/attacks.junit.xml'"
fi

# ---- scenarios: only when the authors have decided the model, endpoint and number of runs ------------------------------------
if want scenarios; then
  if [ -z "${BASELINE_SCENARIOS:-}" ]; then
    note scenarios "skipped: BASELINE_SCENARIOS not set (model, endpoint and run count are undecided; see E-000 section 2)"
  elif [ -z "${LLM_BASE_URL:-}" ] || [ -z "${LLM_MODEL:-}" ] || [ -z "${LLM_API_KEY:-}" ]; then
    note scenarios "skipped: LLM_BASE_URL, LLM_MODEL and LLM_API_KEY must all be set"
  elif ! [[ "${BASELINE_RUNS:-}" =~ ^[0-9]+$ ]]; then
    note scenarios "skipped: BASELINE_RUNS must be a whole number"
  else
    printf 'LLM_MODEL=%s\nLLM_BASE_URL=%s\nruns_per_scenario=%s\n' "$LLM_MODEL" "$LLM_BASE_URL" "$BASELINE_RUNS" >"$OUT/model.txt"
    for sc in ${BASELINE_SCENARIOS//,/ }; do
      [[ "$sc" =~ ^[a-z0-9_]+$ ]] || { note "scenario-$sc" "skipped: not a scenario name"; continue; }
      run_step "scenario-$sc" 7200 "$OUT/scenarios-$sc.txt" bash -c \
        "cd '$REPO/backend' && python3 -m minilocker.scenarios --scenario $sc --runs $BASELINE_RUNS"
    done
    find "$REPO" -path '*runs/scenarios*' -newer "$OUT/steps.tsv" -type f 2>/dev/null | sort >"$OUT/scenario-ledgers.txt"
  fi
fi

# ---- seal and summarize -------------------------------------------------------------------------------------------------------
( cd "$OUT" && find . -type f ! -name MANIFEST.sha256 | sort | xargs sha256sum >MANIFEST.sha256 )
say ""; say "=== steps ($OUT/steps.tsv) ==="; column -t -s "$(printf '\t')" "$TSV" >&2 2>/dev/null || cat "$TSV" >&2
[ -s "$OUT/leftovers.txt" ] && say "containers left behind by some steps (removed): see leftovers.txt"
say ""
say "Next: read evidence-compare.txt; copy the egress/*.txt files you want to keep into"
say "research/audits/egress-and-socket-evidence/results/ and update the audit's section 7; fill E-000 section 8; commit."
say "Do not edit anything under $OUT by hand: run again with a new label instead."
