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
