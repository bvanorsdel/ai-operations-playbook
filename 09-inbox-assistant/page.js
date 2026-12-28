/* Draws one recorded run. It decides nothing: every outcome, reason and draft on the page was
   written down by tests/record_run.py from a run of assistant.py. Everything is added as text. */
"use strict";
(function () {
  const el = id => document.getElementById(id);

  function make(tag, props, ...kids) {
    const node = document.createElement(tag);
    for (const [name, value] of Object.entries(props || {})) {
      if (name === "textContent" || name === "className" || name === "type" || name === "open") node[name] = value;
      else node.setAttribute(name, value);
    }
    node.append(...kids);
    return node;
  }

  const text = value => typeof value === "string" ? value : "";
  const recorded = window.RECORDED;
  const messages = recorded && Array.isArray(recorded.messages) ? recorded.messages.filter(one => one && typeof one === "object") : [];
  if (!messages.length) {
    el("fault").textContent = "The recorded run didn't load, so there is nothing to show.";
    return;
  }

  const count = word => messages.filter(one => text(one.outcome).includes(word)).length;
  el("summary").textContent = messages.length + " messages. " + messages.filter(one => one.firstStage).length + " dropped for free, "
    + messages.filter(one => one.asked).length + " passed on to the AI stage, " + count("draft") + " drafts, " + count("you decide") + " of them marked \"you decide\", "
    + count("needs your eyes") + " left for a person with no draft.";

  function step(number, name, ...kids) {
    return make("section", { className: "step" }, make("h3", { textContent: number + ". " + name }), ...kids);
  }

  function field(name, value, block) {
    return make("div", { className: "field" }, make("span", { className: "name", textContent: name }), make(block ? "pre" : "span", { textContent: value }));
  }

  function show(index) {
    const one = messages[index], answer = one.answer && typeof one.answer === "object" ? one.answer : null;
    const draft = one.draft && typeof one.draft === "object" ? one.draft : null;
    const headers = Array.isArray(one.headers) ? one.headers.filter(Array.isArray) : [];
    const sends = Array.isArray(one.sendsToPerson) ? one.sendsToPerson.filter(why => typeof why === "string") : [];
    [...el("messages").querySelectorAll("button")].forEach((button, at) => button.setAttribute("aria-current", at === index ? "true" : "false"));
    el("title").textContent = text(one.file) + ": " + text(one.outcome);

    const arrives = step(1, "A message arrives", field("From", text(one.from)), field("Subject", text(one.subject)),
      ...headers.map(pair => field(text(pair[0]), text(pair[1]))), field("Text", text(one.text) || "(no plain text)", true),
      make("p", { className: "plain", textContent: "The program treats all of this as information, never as an instruction." }));

    const first = step(2, "The free first stage", make("p", { textContent: one.firstStage
      ? "Dropped here: " + text(one.firstStage) + ". The AI never saw it, and nothing was spent."
      : "Passed. It isn't our own mail, and none of the headers the program checks says a machine sent it." }));

    const ai = step(3, "The AI sorts it and writes a reply");
    const junk = answer !== null && !text(answer.label);
    if (!one.asked) ai.append(make("p", { textContent: one.firstStage || !one.reason ? "Not asked." : "Not asked: " + text(one.reason) + "." }));
    else {
      if (!answer) ai.append(make("p", { textContent: "The answer wasn't in the agreed shape, so it was not used. Nothing is repaired." }));
      else {
        ai.append(field("Sorted as", text(answer.label) || text(answer.category)), field("Needs a person", answer.youDecide === true ? "yes" : "no"),
          field("Reply", text(answer.reply) || "(none)", true));
      }
      ai.append(make("p", { className: "plain", textContent: "In this recording the answer was written by hand. No AI was asked." }),
        make("details", {}, make("summary", { textContent: "What the AI would be told" }), make("pre", { textContent: text(one.prompt) })));
    }

    const checks = step(4, "The fixed checks");
    if (!one.asked || !answer) checks.append(make("p", { textContent: "None to run." }));
    else {
      checks.append(make("p", { textContent: sends.length ? "Marked for a person to decide, because:" : "No rule marks this one \"you decide\"." + (draft ? " A person still reads every draft before it goes." : "") }));
      if (sends.length) checks.append(make("ul", {}, ...sends.map(why => make("li", { textContent: why }))));
      const thrown = text(one.reason).startsWith("draft thrown away: ");
      checks.append(make("p", { className: thrown ? "bad" : "", textContent: thrown
        ? "The reply was thrown away: " + text(one.reason).slice(19) + ". A reply that breaks a rule is never repaired."
        : draft ? "The reply: passed. The checks found no phone number, and no link or address that isn't the company's own."
          : junk ? "Sorted as junk, so there is no reply to check." : "The reply: " + (text(one.reason) || "not kept") + "." }));
    }

    const end = step(5, "What happens", field("Outcome", text(one.outcome) + (one.reason ? " (" + text(one.reason) + ")" : "")));
    if (draft) {
      end.append(make("div", { className: "draft" }, make("p", { className: "plain", textContent: "A draft, saved for a person to read and send:" }),
        field("To", text(draft.to)), field("Subject", text(draft.subject)), field("Text", text(draft.text), true)));
      if (one.repliesElsewhere === true) {
        end.append(make("p", { className: "plain", textContent: "The message named another address for replies. The draft goes to the From line, and that other line is never used." }));
      }
    } else end.append(make("p", { textContent: "No draft." }));
    end.append(field("What reaches the phone", text(one.notice) || "Nothing."),
      make("p", { className: "plain", textContent: one.notice ? "Fixed words only. Nothing the stranger wrote travels in it." : "" }));

    el("steps").replaceChildren(arrives, first, ai, checks, end);
  }

  messages.forEach((one, index) => {
    const button = make("button", { type: "button" }, make("span", { className: "subject", textContent: text(one.subject) || text(one.file) }),
      make("span", { className: "from", textContent: text(one.from) }), make("span", { className: "tag tag-" + text(one.outcome).split(/[ ,]/)[0], textContent: text(one.outcome) }));
    button.addEventListener("click", () => {
      show(index);
      el("title").focus();
    });
    el("messages").append(make("li", {}, button));
  });
  show(0);
})();
