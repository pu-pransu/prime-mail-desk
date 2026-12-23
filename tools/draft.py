"""Draft one Prime reply with a fresh API call that reads the whole repo.

Usage:
    python tools/draft.py CASE_DIR [--out draft.md]

CASE_DIR (kept outside Git, it holds customer data) contains:
    thread.txt     the full email thread, oldest first (required)
    c360.txt       the matched customer's Customer 360 rows / plan JSON (optional)
    feedback.txt   reviewer feedback on an earlier draft of this case (optional)
    previous.md    that earlier draft (optional, with feedback.txt)

Credentials: `ant auth login` or ANTHROPIC_API_KEY.
"""
import argparse
import pathlib
import sys

import anthropic

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL = "claude-opus-5-6"
KNOWLEDGE_DIRS = [
    "rules", "voice", "skills", "product-facts", "answers", "data-guide",
    "app-guide", "routing", "examples", "open-questions", "checks",
]


def load_repo() -> str:
    """Every knowledge file, in a fixed order so the prompt cache stays valid."""
    parts = []
    for d in KNOWLEDGE_DIRS:
        for p in sorted((ROOT / d).rglob("*.md")):
            rel = p.relative_to(ROOT).as_posix()
            parts.append(f'<file path="{rel}">\n{p.read_text(encoding="utf-8").strip()}\n</file>')
    return "<repository>\n" + "\n\n".join(parts) + "\n</repository>"


def load_case(case_dir: pathlib.Path) -> str:
    def opt(name):
        p = case_dir / name
        return p.read_text(encoding="utf-8").strip() if p.exists() else None

    thread = opt("thread.txt")
    if not thread:
        sys.exit(f"{case_dir}/thread.txt is missing or empty")
    out = [f"<thread>\n{thread}\n</thread>"]
    c360 = opt("c360.txt")
    out.append(f"<customer360>\n{c360}\n</customer360>" if c360 else
               "<customer360>Not supplied. If an answer depends on the plan, say so in the internal note.</customer360>")
    feedback = opt("feedback.txt")
    if feedback:
        prev = opt("previous.md") or "(not supplied)"
        out.append(f"<previous_draft>\n{prev}\n</previous_draft>\n<reviewer_feedback>\n{feedback}\n</reviewer_feedback>\n"
                   "Re-draft the whole reply applying this feedback. Keep everything the reviewer did not ask to change.")
    out.append("Draft the reply now, following SYSTEM.md.")
    return "\n\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("case_dir", type=pathlib.Path)
    ap.add_argument("--out", type=pathlib.Path)
    args = ap.parse_args()

    client = anthropic.Anthropic()
    with client.beta.messages.stream(
        model=MODEL,
        max_tokens=32000,
        thinking={"type": "adaptive"},
        output_config={"effort": "high"},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=[
            {"type": "text", "text": (ROOT / "SYSTEM.md").read_text(encoding="utf-8")},
            # The whole repo is identical on every call: cache it.
            {"type": "text", "text": load_repo(), "cache_control": {"type": "ephemeral"}},
        ],
        messages=[{"role": "user", "content": load_case(args.case_dir)}],
    ) as stream:
        msg = stream.get_final_message()

    if msg.stop_reason == "refusal":
        sys.exit("The request was declined; check the case input.")
    text = "\n".join(b.text for b in msg.content if b.type == "text").strip()
    u = msg.usage
    print(f"[tokens] input {u.input_tokens}, cache read {u.cache_read_input_tokens}, "
          f"cache write {u.cache_creation_input_tokens}, output {u.output_tokens}", file=sys.stderr)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)


if __name__ == "__main__":
    main()
