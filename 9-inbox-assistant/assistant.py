"""Sort new mail, write draft replies for a person to send, and never send anything.

    python assistant.py sample/inbox --answers sample/answers.json

It reads every .eml file in a folder. A first stage, which costs nothing, drops what no
person needs to answer. A second stage asks an AI to sort each remaining message and
write a reply. Then fixed checks decide what happens to that reply: it is saved as a
draft, marked for a person to decide, or thrown away.

This program holds no code that sends mail or opens a connection. The only thing it
starts is the one command you name in rules.toml. tests/test_no_send.py fails if an
ordinary change adds another way out. It wouldn't stop someone who set out to hide one.
"""
import argparse
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
import tomllib
import unicodedata
from datetime import datetime, timezone
from email import message_from_bytes, policy
from email.message import EmailMessage
from pathlib import Path

HERE = Path(__file__).resolve().parent
CATEGORIES = {
    "how_to": "how-to question",
    "problem": "order problem",
    "billing": "billing question",
    "account": "account question",
    "feedback": "feedback",
    "other": "message",
    "spam": None,
    "automated": None,
}
ADDRESS = re.compile(r"[^@\s<>()\[\],;:\"]+@[^@\s<>()\[\],;:\"]+\.[^@\s<>()\[\],;:\"]+")
# The whole of the part before the @, so that billing!help@ is never taken for help@.
EMAIL_IN_TEXT = re.compile(r"[^\s@<>()\[\]{},;:\"'*]+@[\w-]+(?:\.[\w-]+)+")
# A web address of any kind, a bare name such as shop.example, or four numbers with dots.
LINK_IN_TEXT = re.compile(r"(?:[a-z][a-z0-9+.-]*:/{2}|www\.)\S+|\blocalhost\b\S*|[\w-]+(?:\.[\w-]+)*\.[^\W\d_]{2,}\b(?:/\S*)?"
                          r"|\b\d{1,3}(?:\.\d{1,3}){3}\b(?:/\S*)?")
PLAIN_LINK = re.compile(r"[a-z0-9._~/-]+")  # No question marks and no codes: they can carry a second address.
MESSAGE_ID = re.compile(r"<[^<>\s]+>")
MACHINE_NAMES = ("no-reply", "noreply", "donotreply", "do-not-reply", "mailer-daemon", "postmaster")
FOLDED = {**dict.fromkeys(map(ord, "\u3002\uff61\u00b7\u2022\u2219\u22c5\u30fb"), "."), 0x2212: "-",
          **dict.fromkeys(map(ord, "\u201c\u201d\u201e\u00ab\u00bb"), '"'), **dict.fromkeys(map(ord, "\u2018\u2019\u201a"), "'")}
WRAPPING = ".,;:!?()[]{}<>*\"'"  # What may stand around a link or a word without being part of it.
NO_DRAFT = "needs your eyes, no draft"


def plain(text):
    """The text as a person would read it: look-alike characters folded, invisible ones gone,
    every kind of dash, dot and quote mark made the ordinary one, runs of space made one space, lower case."""
    text = unicodedata.normalize("NFKC", text).translate(FOLDED)
    kept = []
    for character in text:
        kind = unicodedata.category(character)
        if kind == "Cf":
            continue
        kept.append("-" if kind == "Pd" else character)
    return " ".join("".join(kept).split()).casefold()


def uses(words, text):
    """Is one of these words in the text, also when a hyphen or a quote mark stands where a space would?"""
    loose = " ".join(re.sub(r"[->]", " ", text).split())
    return any(plain(word) in text or plain(word) in loose for word in words)


def storable(text):
    """Text that can always be written down, whatever arrived."""
    return text.encode("utf-8", "replace").decode("utf-8")


def load_rules(path):
    rules = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    kinds = {"support_address": str, "our_domains": list, "allowed_links": list, "decide_words": list, "money_words": list,
             "max_model_calls": int, "max_per_sender": int, "max_message_chars": int, "max_reply_chars": int}
    for name, kind in kinds.items():
        if not isinstance(rules.get(name), kind):
            raise SystemExit(f"rules: '{name}' is missing, or isn't the kind of value it should be")
    for needed in ("prompt.md", rules.get("help_file", "help.md")):
        if not (HERE / needed).is_file():
            raise SystemExit(f"rules: the file {needed} is missing")
    return rules


def key(raw):
    """A name for the message that says nothing about it."""
    return hashlib.sha256(raw).hexdigest()[:16]


def sender_of(message):
    """The one address the From line gives, or nothing. A line that shows two could name the wrong person."""
    # The line as it was sent. The mail library tidies what it hands back, and not the same way in every version.
    lines = [str(value) for name, value in message.raw_items() if name.casefold() == "from"]
    if len(lines) != 1 or len(lines[0]) > 1000:
        return ""
    written, note = " ".join(lines[0].split()), r"\s*(?:\([^()@]*\))?\s*"
    inside = re.fullmatch(r"[^<>]*<([^<>]*)>" + note, written) or re.fullmatch(r"\s*(\S+)" + note, written)
    found = inside[1].strip() if inside else ""
    # The library's reading is added so that an address hidden in a coded name counts as a second one.
    shown = {address.casefold() for address in ADDRESS.findall(written + " " + str(message["From"]))}
    return found if ADDRESS.fullmatch(found) and shown == {found.casefold()} else ""


def text_parts(part):
    """Every part that is text, leaving out attachments and anything inside an attached message."""
    if part.get_content_disposition() == "attachment" or part.get_content_maintype() == "message":
        return
    if part.is_multipart():
        for inner in part.iter_parts():
            yield from text_parts(inner)
    elif part.get_content_maintype() == "text":
        yield part


def read_message(path, raw=None):
    raw = Path(path).read_bytes() if raw is None else raw
    message = message_from_bytes(raw, policy=policy.default)
    sender, readable, every = sender_of(message), [], []
    for part in text_parts(message):
        words = part.get_content()
        if not isinstance(words, str):
            continue
        words = storable(words.replace("\r\n", "\n"))
        if part.get_content_subtype() == "plain":
            readable.append(words)
            every.append(words)
        else:  # A web page: read it with its formatting taken out, once as gaps and once as nothing.
            every += [html.unescape(re.sub(r"<[^<>]*>", gap, words)) for gap in (" ", "")]
    subject = storable(" ".join(str(message.get("Subject", "")).split()))
    return {
        "file": Path(path).name,
        "key": key(raw),
        "id": str(message.get("Message-ID", "")).strip(),
        "sender": sender,
        "subject": subject[:150],
        "text": "\n\n".join(readable),  # What the AI reads: every plain-text part.
        "checked": "\n".join([subject, *every]),  # What the word lists read: the whole subject and every text part.
        "headers": message,
    }


def skip_reason(mail, rules):
    """Why this message needs no answer, decided without asking the AI. None if it might need one."""
    headers, sender = mail["headers"], mail["sender"].casefold()
    if not sender:
        return "no usable sender"
    name, _, domain = sender.rpartition("@")
    if domain in {d.casefold() for d in rules["our_domains"]}:
        return "our own mail"
    if str(headers.get("Auto-Submitted", "no")).strip().casefold() != "no":
        return "machine mail"
    if str(headers.get("Precedence", "")).strip().casefold() in ("bulk", "list", "junk", "auto_reply"):
        return "machine mail"
    if any(headers.get(h) for h in ("List-Id", "List-Unsubscribe", "X-Auto-Response-Suppress")):
        return "machine mail"
    if str(headers.get("Return-Path", "")).strip() == "<>" or name.startswith(MACHINE_NAMES):
        return "machine mail"
    return None


def build_prompt(mail, rules):
    def safe(text):
        return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    template = (HERE / "prompt.md").read_text(encoding="utf-8")
    values = {"support_address": rules["support_address"], "categories": ", ".join(CATEGORIES),
              "links": " or ".join(rules["allowed_links"]) or "none at all",
              "help": (HERE / rules.get("help_file", "help.md")).read_text(encoding="utf-8"),
              "subject": safe(mail["subject"]), "message": safe(mail["text"])}
    # One pass, so a name in curly brackets inside the message is never filled in a second time.
    return re.sub(r"\{(" + "|".join(values) + r")\}", lambda name: values[name[1]], template)


def ask_command(prompt, rules):
    """Run the one command the rules name, give it the prompt, and return what it printed."""
    words = list(rules.get("model_command") or [])
    if not words:
        raise SystemExit("rules: set model_command, or pass --answers to use recorded answers")
    words[0] = shutil.which(words[0]) or words[0]
    try:
        done = subprocess.run(words, input=prompt.encode("utf-8"), capture_output=True, timeout=rules.get("model_timeout_seconds", 120))
    except (FileNotFoundError, PermissionError):
        raise SystemExit(f"rules: model_command names a program that can't be started: {words[0]}")
    except Exception:  # Too slow, or stopped part-way. The message goes to a person.
        return ""
    return done.stdout.decode("utf-8", "replace") if done.returncode == 0 else ""


def read_answer(printed):
    """The AI's answer if it has exactly the agreed shape, otherwise None. Nothing is repaired."""
    text = printed.strip()
    if len(text) > 20000:
        return None
    fenced = re.fullmatch(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    try:
        answer = json.loads(fenced[1] if fenced else text)
    except (ValueError, RecursionError):
        return None
    if not isinstance(answer, dict) or set(answer) != {"category", "you_decide", "reply"}:
        return None
    if not isinstance(answer["category"], str) or answer["category"] not in CATEGORIES:
        return None
    if not isinstance(answer["you_decide"], bool) or not isinstance(answer["reply"], str):
        return None
    if storable(answer["reply"]) != answer["reply"]:
        return None
    return answer


def allowed_link(found, rules):
    link = re.sub(r"^(https?:/{2})?(www\.)?", "", found).rstrip(WRAPPING)
    if not PLAIN_LINK.fullmatch(link) or re.search(r"/{2}|\.\.", link):
        return False  # A second address tucked inside, a path that climbs out, or letters from another alphabet.
    for allowed in rules["allowed_links"]:
        allowed = plain(allowed).rstrip("/")
        if link == allowed or link.startswith((allowed + "/", allowed + "?", allowed + "#")):
            return True
    return False


def has_phone_number(text):
    """Seven or more digits in a row, with or without the usual punctuation between them."""
    return any(sum(character.isdigit() for character in run) >= 7 for run in re.findall(r"\d[\d\s().,\-/_]*\d", text))


def talks_money(text, rules):
    """A listed money word, or the sign of any currency."""
    return any(unicodedata.category(character) == "Sc" for character in text) or uses(rules["money_words"], text)


def draft_problem(reply, you_decide, rules):
    """Why this reply can't be saved as a draft. None if it can."""
    text = plain(reply)
    if not text:
        return "empty reply"
    if len(reply) > rules["max_reply_chars"]:
        return "reply too long"
    for address in EMAIL_IN_TEXT.findall(text):
        if address != plain(rules["support_address"]):
            return "an email address that isn't ours"
    if re.search(r"(?:[a-z][a-z0-9+.-]*:/{2}|www\.)\S*@", text):
        return "a link that isn't on the list"  # An address inside a link can hide where the link goes.
    for link in LINK_IN_TEXT.findall(EMAIL_IN_TEXT.sub(" ", text)):
        if not allowed_link(link, rules):
            return "a link that isn't on the list"
    for word in text.split():
        word = "".join(character for character in word if unicodedata.category(character) != "Sc").strip(WRAPPING)
        if ("." in word or "@" in word) and not word.isascii():
            return "a link that isn't on the list"  # A name or address in an alphabet the patterns above can't read.
    if has_phone_number(text):
        return "a phone number"
    if not you_decide and talks_money(text, rules):
        return "talks about money without being marked for a person"
    return None


def listed_word(mail, rules):
    """Does the message itself use a word that sends it to a person?"""
    said = plain(mail["checked"])
    return talks_money(said, rules) or uses(rules["decide_words"], said)


def write_draft(mail, reply, label, decide, rules, folder):
    draft = EmailMessage()
    draft["From"] = rules["support_address"]
    draft["To"] = mail["sender"]  # Never the Reply-To line: a stranger wrote that.
    # The subject is a stranger's words too. If it wouldn't pass as a reply, or still holds coded text
    # that a mail program would unfold into something else, the draft gets a plain one.
    coded = "=?" in mail["subject"]
    draft["Subject"] = "Re: " + ("your message" if coded or draft_problem(mail["subject"], True, rules) else mail["subject"])
    if MESSAGE_ID.fullmatch(mail["id"]):
        draft["In-Reply-To"] = mail["id"]
        draft["References"] = mail["id"]
    draft["X-Unsent"] = "1"  # Outlook for Windows opens the file as a draft to edit. Other mail programs ignore it.
    note = f"[YOU DECIDE before this goes: {label}. Nothing below is a promise yet.]\n\n" if decide else ""
    draft.set_content(note + reply.strip() + "\n")
    unfinished = folder / f"{mail['key']}.part"  # Written whole under another name first, so half a draft is never taken for one.
    unfinished.write_bytes(draft.as_bytes())
    unfinished.replace(folder / f"{mail['key']}.eml")


def notice(label, ending):
    """What reaches a phone. Fixed words only, so nothing a stranger wrote can travel in it."""
    return f"Support: {label}, {ending}"


def handle(mail, rules, ask, drafts, budget, seen_senders):
    """Decide what happens to one message. Returns (outcome, category, reason, notice)."""
    reason = skip_reason(mail, rules)
    if reason:
        return "skipped", None, reason, None
    if (drafts / f"{mail['key']}.eml").exists():
        return "skipped", None, "already has a draft", None
    if not mail["text"].strip():
        return "needs your eyes", None, "no plain text to read", notice("message", NO_DRAFT)
    if len(mail["text"]) > rules["max_message_chars"]:
        return "needs your eyes", None, "too long to send to the AI", notice("message", NO_DRAFT)
    sender = mail["sender"].casefold()
    if seen_senders.get(sender, 0) >= rules["max_per_sender"]:
        return "held", None, "enough from this sender for one run", None
    if budget["left"] <= 0:
        return "held", None, "this run's AI calls are used up", None
    seen_senders[sender] = seen_senders.get(sender, 0) + 1
    budget["left"] -= 1
    answer = read_answer(ask(mail))
    if answer is None:
        return "needs your eyes", None, "the AI's answer wasn't in shape", notice("message", NO_DRAFT)
    category, label, listed = answer["category"], CATEGORIES[answer["category"]], listed_word(mail, rules)
    if label is None:
        if listed or answer["you_decide"]:  # The AI called it junk. A listed word, or the AI itself, says a person should look.
            return "needs your eyes", category, "sorted as junk, but may need a person", notice("message", NO_DRAFT)
        return "nothing to do", category, None, None
    decide = answer["you_decide"] or category == "billing" or listed
    problem = draft_problem(answer["reply"], decide, rules)
    if problem:
        return "needs your eyes", category, f"draft thrown away: {problem}", notice(label, NO_DRAFT)
    write_draft(mail, answer["reply"], label, decide, rules, drafts)
    if decide:
        return "draft, you decide", category, None, notice(label, "you decide, draft ready")
    return "draft", category, None, notice(label, "draft ready")


def already_done(log):
    """Messages an earlier run finished with. One that was held gets another turn."""
    done = set()
    if log.exists():
        for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                record = json.loads(line)
                if record["outcome"] != "held":
                    done.add(record["id"])
            except (ValueError, KeyError, TypeError, RecursionError):
                continue  # A line that was cut short. The message it was about gets another turn.
    return done


def run(inbox, rules, ask, drafts, log):
    """Handle every new message in the folder. A fault in the setup stops the run. A fault in one message doesn't."""
    try:
        waiting = sorted(path for path in Path(inbox).iterdir() if path.suffix.casefold() == ".eml")
        drafts.mkdir(parents=True, exist_ok=True)
        log.parent.mkdir(parents=True, exist_ok=True)
        done = already_done(log)
        cut_short = log.exists() and log.stat().st_size > 0 and not log.read_bytes().endswith(b"\n")
        out = log.open("a", encoding="utf-8")
    except OSError:
        raise SystemExit("setup: the inbox folder, the drafts folder or the record can't be used")
    budget, seen_senders, rows, limit = {"left": rules["max_model_calls"]}, {}, [], rules.get("max_file_bytes", 2000000)
    with out:
        if cut_short:
            out.write("\n")
        for path in waiting:
            if not path.is_file():
                continue
            try:
                with path.open("rb") as file:
                    raw = file.read(limit + 1)  # Never more than the limit, however big the file is.
            except OSError:  # Locked, or not ours to read. Nothing is written down, so it gets another turn.
                rows.append((path.name, "needs your eyes", "could not be opened", notice("message", NO_DRAFT)))
                continue
            name = key(raw)
            if name in done:
                continue
            try:
                if len(raw) > limit:
                    raise ValueError  # Too big to be worth reading. It goes to a person like any other that can't be read.
                outcome, category, reason, words = handle(read_message(path, raw), rules, ask, drafts, budget, seen_senders)
            except OSError:  # The message is in hand, so this is the setup: a file or folder the program needs.
                raise SystemExit("setup: the prompt, the help text or the drafts folder can't be used")
            except Exception:  # One message that can't be read mustn't stop the rest. The reason is fixed words.
                outcome, category, reason, words = "needs your eyes", None, "could not be read", notice("message", NO_DRAFT)
            # The record holds no name, address, subject or text. That's what makes it safe to keep.
            out.write(json.dumps({"when": datetime.now(timezone.utc).isoformat(timespec="seconds"), "id": name,
                                  "outcome": outcome, "category": category, "reason": reason}) + "\n")
            out.flush()
            rows.append((path.name, outcome, reason or "", words or ""))
    return rows


def show(line):
    """Print a line, also where the screen can't draw every letter of a file's name."""
    try:
        print(line)
    except UnicodeEncodeError:
        print(line.encode("ascii", "replace").decode("ascii"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("inbox", help="a folder of .eml files")
    parser.add_argument("--rules", default=str(HERE / "rules.toml"))
    parser.add_argument("--answers", help="a file of recorded AI answers, so nothing is asked and nothing is spent")
    parser.add_argument("--drafts", default="drafts")
    parser.add_argument("--log", default="outcomes.jsonl")
    options = parser.parse_args(argv)
    rules = load_rules(options.rules)
    if options.answers:
        recorded = json.loads(Path(options.answers).read_text(encoding="utf-8"))

        def ask(mail):
            answer = recorded.get(mail["file"], "")
            return answer if isinstance(answer, str) else json.dumps(answer)
    else:
        def ask(mail):
            return ask_command(build_prompt(mail, rules), rules)
    rows = run(options.inbox, rules, ask, Path(options.drafts), Path(options.log))
    if not rows:
        show("Nothing new.")
        return 0
    width = max(len(row[0]) for row in rows)
    show(f"{'Message':<{width}}  {'What happened':<18} What reaches your phone, and why")
    for file, outcome, reason, words in rows:
        why = f"({reason})" if reason else ""
        show(f"{file:<{width}}  {outcome:<18} {' '.join(part for part in (words, why) if part)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
