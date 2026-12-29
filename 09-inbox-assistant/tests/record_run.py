"""Records one run of the assistant on the sample mail, for the page that replays it.

    python tests/record_run.py           writes recorded.js
    python tests/record_run.py --check   changes nothing, and fails if recorded.js is out of date

The run is the program's own: the same sample messages and the same recorded answers as the command
in the README. What happened to each message, and whether the AI stage was asked about it, come from that run.
The facts shown beside it, such as which listed word a message used, come from the program's own
functions. Nothing is decided here.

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


def record(inbox=HERE / "sample" / "inbox", answers_file=HERE / "sample" / "answers.json"):
    rules = assistant.load_rules(HERE / "rules.toml")
    answers = json.loads(Path(answers_file).read_text(encoding="utf-8"))
    printed = {}  # What the AI stage was given back, for each message it was really asked about.

    def ask(mail):
        answer = answers.get(mail["file"], "")
        printed[mail["file"]] = answer if isinstance(answer, str) else json.dumps(answer)
        return printed[mail["file"]]

    messages = []
    with tempfile.TemporaryDirectory() as temp:
        drafts = Path(temp) / "drafts"
        rows = assistant.run(inbox, rules, ask, drafts, Path(temp) / "outcomes.jsonl")
        for file, outcome, reason, words in rows:
            entry = {"file": file, "from": "", "subject": "", "text": "", "headers": [], "repliesElsewhere": False, "firstStage": "", "asked": file in printed,
                     "prompt": "", "answer": None, "sendsToPerson": [], "outcome": outcome, "reason": reason, "notice": words, "draft": None}
            messages.append(entry)
            if reason in ("could not be read", "could not be opened"):
                continue  # The program never got as far as reading it, so there is nothing more to show.
            mail = assistant.read_message(Path(inbox) / file)
            lines = {}  # Each header as it arrived. The mail library tidies what it hands back, and not the same way in every version.
            for name, value in mail["headers"].raw_items():
                lines.setdefault(name.casefold(), assistant.storable(" ".join(str(value).split())))
            entry.update({"from": lines.get("from", ""), "subject": mail["subject"], "text": mail["text"].strip(),
                          "headers": [[name, lines[name.casefold()]] for name in SHOWN if name.casefold() in lines],
                          "repliesElsewhere": "reply-to" in lines and mail["sender"].casefold() not in lines["reply-to"].casefold(),
                          "firstStage": assistant.skip_reason(mail, rules) or ""})
            if entry["asked"]:
                answer, said = assistant.read_answer(printed[file]), assistant.plain(mail["checked"])
                entry["prompt"] = assistant.build_prompt(mail, rules)
                if answer:
                    entry["answer"] = {"category": answer["category"], "label": assistant.CATEGORIES[answer["category"]] or "",
                                       "youDecide": answer["you_decide"], "reply": answer["reply"]}
                    sends = ["the AI asked for a person"] if answer["you_decide"] else []
                    if answer["category"] == "billing":
                        sends.append("billing always goes to a person")
                    sends += [f"the message uses a listed word: {word}" for word in rules["decide_words"] if assistant.uses([word], said)]
                    if assistant.talks_money(said, rules):
                        sends.append("the message talks about money")
                    entry["sendsToPerson"] = sends
            if outcome.startswith("draft"):
                made = message_from_bytes((drafts / f"{mail['key']}.eml").read_bytes(), policy=policy.default)
                entry["draft"] = {"to": str(made["To"]), "subject": str(made["Subject"]), "text": made.get_content().strip()}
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
