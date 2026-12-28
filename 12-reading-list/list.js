"use strict";
/* Draws the reading list. Sample stories you dismiss are remembered in this browser only. A list you paste is forgotten when the tab closes. Nothing is sent anywhere. */
(() => {
  const el = id => document.getElementById(id);
  const make = (tag, props = {}, ...kids) => {
    const node = Object.assign(document.createElement(tag), props);
    node.append(...kids);
    return node;
  };
  const KEY = "reading-list-dismissed";
  const sample = (window.STORIES && Array.isArray(window.STORIES.days)) ? window.STORIES : { days: [] };
  let mine = null, prepared = null, day = null, category = "", hiddenView = false, dismissed = {};
  try {
    const saved = JSON.parse(localStorage.getItem(KEY));
    if (saved && typeof saved === "object" && !Array.isArray(saved)) dismissed = saved;
  } catch (error) { /* Nothing saved, or something this page didn't write. Start with nothing dismissed. */ }
  const remember = () => {
    try {
      localStorage.setItem(KEY, JSON.stringify(Object.fromEntries(Object.entries(dismissed).filter(([id]) => !id.startsWith("mine-")))));
    } catch (error) { /* Private windows can refuse. The list still works until the tab closes. */ }
  };
  const days = () => (mine ? [mine] : []).concat(sample.days);
  const host = url => {
    try {
      return new URL(url).hostname.replace(/^www\./, "");
    } catch (error) {
      return "link";
    }
  };

  function card(story) {
    const box = make("article", { className: "story" }, make("h3", { textContent: story.title }), make("p", { textContent: story.summary }));
    if (story.pick && story.why) box.prepend(make("p", { className: "why" }, make("b", { textContent: "Read first: " }), story.why));
    const links = make("p", { className: "links" });
    story.links.forEach((link, index) => {
      if (!/^https?:\/\//i.test(link.url)) return;
      const a = make("a", { href: link.url, rel: "noopener noreferrer", target: "_blank", textContent: (index ? "Also: " : "Source: ") + host(link.url) });
      links.append(a, " ");
    });
    box.append(links, make("p", { className: "from", textContent: "Carried by " + story.issues.join(", ") + "." }));
    const buttons = make("p", { className: "choices" });
    const choose = (label, value) => {
      const button = make("button", { type: "button", textContent: label });
      button.addEventListener("click", () => {
        if (value) dismissed[story.id] = value;
        else delete dismissed[story.id];
        remember();
        draw();
        // The card that held this button is gone. Put the keyboard on the count of what is left.
        el("count").focus();
      });
      buttons.append(button, " ");
    };
    if (dismissed[story.id]) choose("Put back");
    else {
      choose("Already read", "read");
      choose("Not interested", "skip");
    }
    box.append(buttons);
    return box;
  }

  /* focus names the button that was just pressed. Redrawing replaces it, so the keyboard is given its place back. */
  function draw(focus) {
    const all = days();
    if (!all.length) {
      el("stories").replaceChildren(make("p", { textContent: "No stories yet." }));
      return;
    }
    if (!all.includes(day)) day = all[0];
    const count = list => list.filter(story => Boolean(dismissed[story.id]) === hiddenView).length;
    el("days").replaceChildren(...all.map((one, index) => {
      const button = make("button", { type: "button", textContent: (one.label || one.date) + " (" + count(one.stories) + ")" });
      button.setAttribute("aria-pressed", String(one === day));
      button.addEventListener("click", () => { day = one; category = ""; draw("day" + index); });
      if (focus === "day" + index) setTimeout(() => button.focus());
      return button;
    }));
    const toggle = make("button", { type: "button", id: "hidden", textContent: hiddenView ? "Back to the list" : "Dismissed stories" });
    toggle.addEventListener("click", () => { hiddenView = !hiddenView; draw("hidden"); });
    if (focus === "hidden") setTimeout(() => toggle.focus());
    el("days").append(toggle);

    const words = el("find").value.trim().toLowerCase();
    const live = day.stories.filter(story => Boolean(dismissed[story.id]) === hiddenView
      && (!words || (story.title + " " + story.summary).toLowerCase().includes(words)));
    const names = [...new Set(live.map(story => story.category))];
    if (!names.includes(category)) category = "";
    el("cats").replaceChildren(...[""].concat(names).map(name => {
      const button = make("button", { type: "button", textContent: (name || "Everything") + " (" + (name ? live.filter(story => story.category === name).length : live.length) + ")" });
      button.setAttribute("aria-pressed", String(name === category));
      button.addEventListener("click", () => { category = name; draw("cat" + name); });
      if (focus === "cat" + name) setTimeout(() => button.focus());
      return button;
    }));
    const shown = live.filter(story => !category || story.category === category);
    el("count").textContent = shown.length + (shown.length === 1 ? " story" : " stories") + (hiddenView ? " dismissed" : "") + ".";
    const out = [];
    const picks = shown.filter(story => story.pick);
    if (picks.length && !hiddenView) out.push(make("section", { className: "group picks" }, make("h2", { textContent: "Start here" }), ...picks.map(card)));
    for (const name of names) {
      const rest = shown.filter(story => story.category === name && (hiddenView || !story.pick));
      if (rest.length) out.push(make("section", { className: "group" }, make("h2", { textContent: name }), ...rest.map(card)));
    }
    if (!out.length) out.push(make("p", { textContent: hiddenView ? "Nothing dismissed on this day." : "Nothing left to read on this day." }));
    el("stories").replaceChildren(...out);
  }

  el("make").addEventListener("click", () => {
    try {
      prepared = Reader.prepare(Reader.split(el("issues").value));
      el("request").value = Reader.promptFor(prepared);
      el("complaint").textContent = "";
      // Shown so you can see how the page divided what you pasted before you send it anywhere.
      el("found").textContent = "Newsletters found: " + prepared.issues.map(issue => issue.name).join(", ") + ".";
    } catch (error) {
      prepared = null;
      el("request").value = "";
      el("found").textContent = "";
      el("complaint").textContent = error.message;
    }
  });
  el("copy").addEventListener("click", () => {
    el("request").select();
    if (navigator.clipboard && el("request").value) navigator.clipboard.writeText(el("request").value).then(() => {
      el("copy").textContent = "Copied";
      setTimeout(() => (el("copy").textContent = "Copy the request"), 1500);
    }, () => {});
  });
  el("show").addEventListener("click", () => {
    if (!prepared) return void (el("complaint").textContent = "Make the request first, so this page knows which links exist.");
    const result = Reader.check(el("answer").value, prepared);
    el("complaint").textContent = result.stories.length ? "" : "No story in that answer passed the checks.";
    el("thrown").replaceChildren(
      ...result.thrown.map(story => make("li", {}, make("b", { textContent: "Thrown away: " }), story.title + ": " + story.why)),
      ...result.notes.map(note => make("li", { textContent: note })));
    if (!result.stories.length) return;
    for (const id of Object.keys(dismissed)) if (id.startsWith("mine-")) delete dismissed[id];
    mine = { label: "Your list", stories: result.stories.map((story, index) => Object.assign({ id: "mine-" + (index + 1) }, story)) };
    day = mine;
    category = "";
    hiddenView = false;
    draw();
    el("list").scrollIntoView({ behavior: "smooth" });
  });
  el("reset").addEventListener("click", () => {
    mine = prepared = null;
    for (const id of Object.keys(dismissed)) if (id.startsWith("mine-")) delete dismissed[id];
    for (const id of ["issues", "request", "answer"]) el(id).value = "";
    el("thrown").replaceChildren();
    el("complaint").textContent = "";
    el("found").textContent = "";
    draw();
  });
  el("find").addEventListener("input", () => draw());
  draw();
})();
