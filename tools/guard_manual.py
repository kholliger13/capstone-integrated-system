"""Print the exact prompt or apply the production guard to a manual run."""

import argparse
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ai.genai_client import RUNS
from ai.margin_evidence import build_messages, frozen_question_inputs, guard_manual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--print-prompt", action="store_true")
    choice.add_argument("file", nargs="?", type=Path)
    parser.add_argument("--model", help="Model ID used for the manual run")
    args = parser.parse_args()
    inputs = frozen_question_inputs()
    if args.print_prompt:
        for message in build_messages(*inputs):
            print(f"{message['role'].upper()}\n{message['content']}\n")
        return 0

    path = args.file.resolve()
    if path.parent != RUNS.resolve() or not path.name.startswith("manual_") or path.suffix != ".json":
        parser.error("Use a data/ai_runs/manual_*.json file.")
    if not args.model:
        parser.error("--model is required for manual output.")
    record = guard_manual(path.read_text(), args.model, *inputs)
    print(f"{record['status']} · {record['final_assessment']} · {record['reason']}")
    return 0 if record["status"] == "ACCEPTED" else 1


if __name__ == "__main__":
    sys.exit(main())
