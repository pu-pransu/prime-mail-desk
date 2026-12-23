"""Draft one Prime reply with a fresh API call that reads the whole repo.

Usage:
    python tools/draft.py CASE_DIR [--out draft.md]

CASE_DIR (kept outside Git, it holds customer data) contains:
    thread.txt     the full email thread, oldest first (required)
    c360.txt       the matched customer's Customer 360 rows / plan JSON (optional)
    feedback.txt   reviewer feedback on an earlier draft of this case (optional)
    previous.md    that earlier draft (optional, with feedback.txt)

Credentials: `ant auth login` or ANTHROPIC_API_KEY. The web app (python -m app.server) uses the same call.
"""
import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from app import drafter  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("case_dir", type=pathlib.Path)
    ap.add_argument("--out", type=pathlib.Path)
    args = ap.parse_args()

    def opt(name):
        p = args.case_dir / name
        return p.read_text(encoding="utf-8").strip() if p.exists() else None

    thread = opt("thread.txt")
    if not thread:
        sys.exit(f"{args.case_dir}/thread.txt is missing or empty")
    history = []
    if opt("feedback.txt"):
        history = [{"draft": opt("previous.md") or "(not supplied)", "feedback": opt("feedback.txt")}]
    result = drafter.run(drafter.build_case(thread, opt("c360.txt"), history))
    u = result["usage"]
    print(f"[tokens] input {u['input']}, cache read {u['cache_read']}, cache write {u['cache_write']}, "
          f"output {u['output']}, about ${u['cost_usd']}", file=sys.stderr)
    if args.out:
        args.out.write_text(result["raw"] + "\n", encoding="utf-8")
    else:
        print(result["raw"])


if __name__ == "__main__":
    main()
