"""Records one run of the assistant on the sample mail, for the page that replays it.

    python tests/record_run.py           writes recorded.js
    python tests/record_run.py --check   changes nothing, and fails if recorded.js is out of date

The run is the program's own: the same sample messages and the same recorded answers as the command
in the README. What happened to each message comes from that run. The facts shown beside it, such as
which listed word a message used, come from the program's own functions. Nothing is decided here.

It lives with the tests because it isn't part of the program. The check that the program can't send
covers assistant.py alone, and this file needs things that file may not use.
"""
import json
import sys
import tempfile
from email import message_from_bytes, policy
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import assistant  # noqa: E402

SHOWN = ("Reply-To", "Auto-Submitted", "Precedence", "List-Id", "List-Unsubscribe", "Return-Path")


def record():
    rules = assistant.load_rules(HERE / "rules.toml")
    answers = json.loads((HERE / "sample" / "answers.json").read_text(encoding="utf-8"))

    def ask(mail):
        answer = answers.get(mail["file"], "")
        return answer if isinstance(answer, str) else json.dumps(answer)

    messages = []
    with tempfile.TemporaryDirectory() as temp:
        drafts = Path(temp) / "drafts"
        rows = assistant.run(HERE / "sample" / "inbox", rules, ask, drafts, Path(temp) / "outcomes.jsonl")
        for file, outcome, reason, words in rows:
            mail = assistant.read_message(HERE / "sample" / "inbox" / file)
            headers, dropped = mail["headers"], assistant.skip_reason(mail, rules)
            answer = None if dropped else assistant.read_answer(ask(mail))
            said, sends = assistant.plain(mail["checked"]), []
            if answer and assistant.CATEGORIES[answer["category"]]:
                if answer["you_decide"]:
                    sends.append("the AI asked for a person")
                if answer["category"] == "billing":
                    sends.append("billing always goes to a person")
                sends += [f"the message uses a listed word: {word}" for word in rules["decide_words"] if assistant.uses([word], said)]
                if assistant.talks_money(said, rules):
                    sends.append("the message talks about money")
            written, draft = drafts / f"{mail['key']}.eml", None
            if written.exists():
                made = message_from_bytes(written.read_bytes(), policy=policy.default)
                draft = {"to": str(made["To"]), "subject": str(made["Subject"]), "text": made.get_content().strip()}
            messages.append({
                "file": file,
                "from": str(headers.get("From", "")),
                "subject": mail["subject"],
                "text": mail["text"].strip(),
                "headers": [[name, str(headers[name])] for name in SHOWN if headers.get(name)],
                "firstStage": dropped or "",
                "asked": not dropped,
                "prompt": "" if dropped else assistant.build_prompt(mail, rules),
                "answer": answer and {"category": answer["category"], "label": assistant.CATEGORIES[answer["category"]] or "",
                                      "youDecide": answer["you_decide"], "reply": answer["reply"]},
                "sendsToPerson": sends,
                "outcome": outcome,
                "reason": reason,
                "notice": words,
                "draft": draft,
            })
    return {"address": rules["support_address"], "links": rules["allowed_links"], "messages": messages}


def as_file(run):
    return ("// One recorded run of assistant.py on the sample mail. Written by tests/record_run.py. Don't edit it by hand.\n"
            "window.RECORDED = " + json.dumps(run, indent=1, ensure_ascii=False) + ";\n")


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--check"]):
        sys.exit("Use: python tests/record_run.py [--check]")
    target, text = HERE / "recorded.js", as_file(record())
    if sys.argv[1:] == ["--check"]:
        current = target.read_text(encoding="utf-8").replace("\r\n", "\n") if target.is_file() else ""
        sys.exit(0 if current == text else "recorded.js is out of date. Run: python tests/record_run.py")
    target.write_text(text, encoding="utf-8", newline="\n")
    print("Recorded " + str(len(json.loads(text[text.index("{"):text.rindex(";")])["messages"])) + " messages in recorded.js.")
