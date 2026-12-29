"""Grade AI-written text one item at a time, in a browser, on your own computer.

    python grade.py sample/messages.csv
    python grade.py sample/messages.csv --sample 25

The sheet needs these columns: id, text, context, grade, notes. Extra columns are
left alone. Each click saves to the sheet right away. Nothing leaves your computer.

One person at a time per sheet: a second copy refuses to start. Close the sheet in other
programs first. If you change a message after grading it, clear its grade, because this
can't tell which wording was graded. Keep the sheet in a private folder.

--sample shows a random set, the same one all day, for a daily spot check.
"""
import argparse
import codecs
import csv
import datetime
import hashlib
import io
import json
import os
import random
import secrets
import shutil
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

GRADES = {
    "correct": "Correct, and I would send it",
    "wrong": "Something in it is untrue",
    "cannot-tell": "I cannot check it",
    "would-not-send": "True, but I would not send it",
}
REQUIRED = ("id", "text", "context", "grade", "notes")
PAGE = Path(__file__).with_name("index.html")
MAX_BODY = 64 * 1024


class Stale(ValueError):
    """The page is showing something that is no longer in the sheet."""


def read_sheet(path):
    """Read the whole sheet, or refuse it. A sheet read wrongly would be saved wrongly."""
    with open(path, encoding="utf-8-sig", newline="") as source:
        try:
            lines = list(csv.reader(source, strict=True))
        except csv.Error as error:
            raise ValueError(f"the sheet has a formatting problem ({error})") from None
    fields, rows = (lines[0], lines[1:]) if lines else ([], [])
    missing = [column for column in REQUIRED if column not in fields]
    if missing:
        raise ValueError(f"the sheet has no column named: {', '.join(missing)}")
    if not all(fields) or len(set(fields)) != len(fields):
        raise ValueError("every column needs its own name")
    for number, row in enumerate(rows, 1):
        if len(row) != len(fields):
            raise ValueError(f"item {number} has {len(row)} columns, and the heading has {len(fields)}")
    rows = [dict(zip(fields, row)) for row in rows]
    ids = [row["id"] for row in rows]
    if not ids or not all(ids) or len(set(ids)) != len(ids):
        raise ValueError("every item needs its own id")
    for number, row in enumerate(rows, 1):
        if row["grade"] and row["grade"] not in GRADES:
            raise ValueError(f"item {number} has a grade this page does not know")
    return fields, rows


def version(row):
    """Changes whenever anything on the page changes, so an old tab can't undo a newer grade."""
    return hashlib.sha256(json.dumps([row[c] for c in ("text", "context", "grade", "notes")]).encode()).hexdigest()[:16]


class Sheet:
    def __init__(self, path, sample=None, seed=None):
        self.path = Path(path).resolve()
        self.lock = threading.Lock()
        ids = [row["id"] for row in read_sheet(self.path)[1]]
        self.shown = ids
        if sample is not None:
            if sample < 1:
                raise ValueError("--sample must be at least 1")
            seed = seed or datetime.date.today().isoformat()
            drawn = set(random.Random(seed).sample(ids, min(sample, len(ids))))
            self.shown = [i for i in ids if i in drawn]

    def rows(self):
        shown = set(self.shown)
        return [
            {**{c: row[c] for c in REQUIRED}, "version": version(row)}
            for row in read_sheet(self.path)[1] if row["id"] in shown
        ]

    def save(self, item, grade, notes, seen):
        if item not in self.shown:
            raise ValueError("that item is not in this set")
        if grade not in GRADES:
            raise ValueError("unknown grade")
        notes = " ".join(str(notes or "").split())
        if notes[:1] in ("=", "+", "-", "@"):
            notes = "'" + notes  # stops a spreadsheet running the note as a formula
        with self.lock:
            fields, rows = read_sheet(self.path)
            row = next((r for r in rows if r["id"] == item), None)
            if row is None or version(row) != seen:
                raise Stale("this item changed in the sheet; reload the page before grading it")
            row["grade"], row["notes"] = grade, notes
            self.write(fields, rows)
        return {"grade": grade, "notes": notes, "version": version(row)}

    def claim(self):
        """Leave a marker beside the sheet, so nobody else can start grading it."""
        marker = self.path.with_name(self.path.name + ".grading")
        try:
            os.close(os.open(marker, os.O_CREAT | os.O_EXCL))
        except FileExistsError:
            raise ValueError(f"someone is already grading this sheet. If not, delete {marker}") from None
        return marker

    def write(self, fields, rows):
        """Write a copy, then swap it in, so a crash never leaves half a sheet."""
        text = io.StringIO()
        writer = csv.DictWriter(text, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
        # A new, uniquely named file, so nothing already in the folder is overwritten.
        handle, copy = tempfile.mkstemp(prefix="grading-", suffix=".tmp", dir=self.path.parent)
        try:
            # Excel marks its files with a few leading bytes. Keep them only if they were there.
            marked = self.path.read_bytes().startswith(codecs.BOM_UTF8)
            with os.fdopen(handle, "w", encoding="utf-8-sig" if marked else "utf-8", newline="") as target:
                target.write(text.getvalue())
            shutil.copymode(self.path, copy)
            os.replace(copy, self.path)
        except PermissionError:
            raise ValueError("cannot save; close the sheet in any other program and try again") from None
        finally:
            if os.path.exists(copy):
                os.chmod(copy, 0o600)  # Windows won't delete a read-only file
                os.unlink(copy)


class Handler(BaseHTTPRequestHandler):
    sheet = None
    session = None  # new each run, so a page left open from an earlier run cannot save

    def log_message(self, *_):
        pass

    def reply(self, status, body, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        # Another site must not be able to show this page inside its own.
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy", "frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(data)

    def from_this_computer(self):
        # Without this, a web page open in the same browser could reach the sheet.
        port = self.server.server_address[1]
        if self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}"):
            return True
        self.reply(403, {"error": "this page only answers its own address"})
        return False

    def do_GET(self):
        if not self.from_this_computer():
            return
        if self.path.partition("?")[0] == "/":
            self.reply(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/items":
            # Someone else signed in to this computer could reach this address. The key is what they don't have.
            if not secrets.compare_digest(self.headers.get("X-Key") or "", self.session):
                return self.reply(403, {"error": "open the full address that grade.py printed when it started"})
            try:
                self.reply(200, {"grades": GRADES, "items": self.sheet.rows()})
            except ValueError as error:
                self.reply(400, {"error": str(error)})
            except OSError:
                self.reply(500, {"error": "cannot read the sheet"})
        else:
            self.reply(404, {"error": "not found"})

    def do_POST(self):
        if not self.from_this_computer():
            return
        if self.path != "/grade" or self.headers.get_content_type() != "application/json":
            return self.reply(400, {"error": "bad request"})
        try:
            size = int(self.headers.get("Content-Length") or 0)
            if not 0 < size <= MAX_BODY:
                raise ValueError("note is too long")
            body = json.loads(self.rfile.read(size))
            if not isinstance(body, dict) or body.get("session") != self.session:
                raise Stale("this page is from an earlier run; reload it")
            saved = self.sheet.save(body.get("id"), body.get("grade"), body.get("notes"), body.get("version"))
            self.reply(200, saved)
        except Stale as error:
            self.reply(409, {"error": str(error)})
        except (ValueError, TypeError) as error:
            self.reply(400, {"error": str(error)})
        except OSError:
            self.reply(500, {"error": "cannot save the sheet"})


def make_server(sheet, port):
    handler = type("SheetHandler", (Handler,), {"sheet": sheet, "session": secrets.token_urlsafe(16)})
    # On Windows, address reuse would let two copies share one port and show the wrong sheet.
    server = type("SheetServer", (ThreadingHTTPServer,), {"allow_reuse_address": os.name != "nt"})
    return server(("127.0.0.1", port), handler)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Grade AI-written text in your browser.")
    parser.add_argument("sheet")
    parser.add_argument("--sample", type=int, metavar="N")
    parser.add_argument("--seed")
    parser.add_argument("--port", type=int, default=8765)
    options = parser.parse_args(argv)
    try:
        sheet = Sheet(options.sheet, options.sample, options.seed)
        marker = sheet.claim()
    except (OSError, ValueError) as error:
        print(f"Cannot start: {error}", file=sys.stderr)
        return 1
    try:
        server = make_server(sheet, options.port)
        key = server.RequestHandlerClass.session
        print(f"Open http://127.0.0.1:{server.server_address[1]}/?key={key}\nPress Ctrl+C here when you are done.", flush=True)
        server.serve_forever()
    except OSError as error:
        print(f"Cannot start: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        pass
    finally:
        marker.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
