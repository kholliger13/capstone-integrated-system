# Codex clean-room run

Started December 7, 2026 at 12:44:56 EST on macOS 26.6.2 (25G83),
Python 3.13.15. The independent GitHub clone checked out
`35a1262be65f5bf4724bd8b97c61e531302c655c`. Local Prompt 7 working
HEAD at clone time was `71a7248`. The temporary checkout had no
`.env`, and the Streamlit check ran with `GENAI_API_KEY` unset.

| Command or check | Observed result | Elapsed |
|---|---|---:|
| `mktemp -d /private/tmp/capstone-cold.XXXXXXXX` | Created an independent temporary parent | <1 s |
| `date '+%Y-%m-%d %H:%M:%S %Z'`, `sw_vers`, `python3.13 --version`, `git rev-parse HEAD` | Recorded host and local revision | <1 s |
| `git clone https://github.com/kholliger13/capstone-integrated-system checkout` | Default sandbox could not resolve github.com | 0.131 s |
| Same clone command with approved network access | Clone succeeded | 0.603 s |
| `git rev-parse HEAD`, `test ! -e .env`, `test -x review.sh`, `sed -n '1,130p' README.md`, `ls` | Confirmed published revision and absence of the key file and review script | <1 s |
| `python3.13 -m venv .venv` | Created a fresh virtual environment | 1.325 s |
| `source .venv/bin/activate` | Activated the environment | <1 s |
| `python -m pip install -r requirements.txt` | Installed pinned dependencies | 11.487 s |
| `python -m unittest discover -s tests -v` | All 56 published tests passed | 10.873 s |
| `./review.sh` | File absent in published revision, exit 127 | 0.002 s |
| `env -u GENAI_API_KEY .venv/bin/python` with the smoke procedure below | Headless server healthy and all four published pages rendered | 13.170 s |
| `python3.13` calling `shutil.rmtree` on the known temporary parent | Removed the complete temporary checkout and environment | <1 s |

The smoke procedure started
`python -m streamlit run app.py --server.headless=true --server.address=127.0.0.1 --server.port=8767 --browser.gatherUsageStats=false`.
It polled `/_stcore/health` on the localhost server and then used
`streamlit.testing.v1.AppTest` to render Valuation, Portfolio, Committee and
Ask the analyst with the key unset. Ask the analyst displayed its expected
blocked-answer notices from the curated replay. The server was terminated after
verification.

The first failure was sandbox DNS and the authorized retry recovered it.
The first published-workflow blocker was the missing review script.
The interim README in the working repository documents `./review.sh`
and preserves the working clean-install commands. A published cold run
of Prompt 7 depends on the analyst pushing those local commits.

## Published Prompt 7 follow-up

Started December 7, 2026 at 19:39:44 EST on macOS 26.6.2 (25G83)
with Python 3.13.15. A new independent GitHub clone checked out
`219d3f0618b4e4d4a6a7fb3b8eb004a98138c15c`. This revision contained the
interim README and executable review script. No `.env` was present, and
the GenAI environment variable was unset.

| Command or check | Result | Elapsed |
|---|---|---:|
| `mktemp -d /private/tmp/capstone-prompt7.XXXXXXXX` | Created a new independent temporary parent | <1 s |
| `date '+%Y-%m-%d %H:%M:%S %Z'`, `sw_vers`, `python3.13 --version` | Recorded timestamp and host environment | <1 s |
| `git clone https://github.com/kholliger13/capstone-integrated-system <temporary-parent>/checkout` | Cloned GitHub with approved network access | 0.734 s |
| `unset GENAI_API_KEY`, `git rev-parse HEAD`, `test ! -e .env`, `sed -n '12,33p' README.md` | Verified revision, absence of a key file and published setup commands | <1 s |
| `python3.13 -m venv .venv` | Created a fresh environment | 1.307 s |
| `source .venv/bin/activate` | Activated the environment | <1 s |
| `python -m pip install -r requirements.txt` | Installed the pinned dependencies | 11.548 s |
| `./review.sh` | Tests, numbers audit and mutation check, locked record, attribution, facts and scorecard passed | 37.235 s |
| `env -u GENAI_API_KEY .venv/bin/python` with the headless smoke procedure above | Server healthy and all four pages rendered | 13.803 s |
| `python3.13` calling `shutil.rmtree` on the new temporary parent | Removed the checkout and environment | <1 s |

The published review ran 58 tests with zero failures. The audit reported
476 checked figures, 331 untraced and zero mismatches. The mutation
self-test caught the deliberate change from $269.25 to $269.26. The
Committee displayed a current scorecard and the evidence-weight limitation.
Ask the analyst displayed the expected guarded blocks recorded in its
no-key replay. The server was stopped before deleting the checkout.

The follow-up had no workflow failure and required no additional README
change. It closes the earlier published-revision gap.
