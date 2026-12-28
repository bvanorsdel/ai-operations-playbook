"use strict";
/* Draws window.MAP (map-data.js) as a building you can walk around. The panel works on its own if 3D can't start. */
(() => {
  const { floors, states, parts, rows, outside, links, tours } = window.MAP;
  const WIDTH = 66, DEPTH = 30;
  const el = id => document.getElementById(id);
  const color = floor => getComputedStyle(document.documentElement).getPropertyValue("--" + floor).trim();
  const make = (tag, props = {}, ...kids) => {
    const node = Object.assign(document.createElement(tag), props);
    node.append(...kids);
    return node;
  };

  const floorOf = Object.fromEntries(floors.map(f => [f.id, f]));
  const part = {};
  for (const [id, floor, name, does, state, landmark] of parts) part[id] = { id, floor, name, does, state, landmark, to: [], from: [] };
  const link = {};
  for (const [id, kind, why] of links) {
    const [a, b] = id.split(">");
    link[id] = { id, kind, why, a: part[a], b: part[b] };
    part[a].to.push(link[id]);
    part[b].from.push(link[id]);
  }
  const spread = (i, count, size) => count === 1 ? 0 : (i / (count - 1) - 0.5) * size;
  for (const [floor, lines] of Object.entries(rows))
    lines.forEach((line, r) => line.forEach((id, c) => {
      part[id].at = [spread(c, line.length, WIDTH - 12), floorOf[floor].y + 1.3, spread(r, lines.length, DEPTH - 10)];
    }));
  for (const [id, at] of Object.entries(outside)) part[id].at = at;

  /* What is lit: nothing, one part and its links, or one step of a walk. */
  let chosen = null, tour = null, step = 0, playing = 0, scene3d = null;
  let litParts = null, litLinks = null;

  function show() {
    const on = tour ? tour.steps[step].l.map(id => link[id]) : chosen ? [...chosen.to, ...chosen.from] : null;
    litLinks = on && new Set(on);
    litParts = on && new Set([...on.flatMap(l => [l.a, l.b]), ...(chosen ? [chosen] : [])]);
    drawPanel();
    for (const b of el("tours").children) b.setAttribute("aria-pressed", String(b.dataset.id ? tour?.id === b.dataset.id : !tour && !chosen));
    scene3d?.refresh();
  }
  function choose(id) { stop(); tour = null; chosen = id ? part[id] : null; show(); scene3d?.look(chosen && [chosen]); }
  function walk(which, i) { chosen = null; tour = which; step = i; show(); scene3d?.look([...litParts]); }
  function stop() { clearInterval(playing); playing = 0; }
  function play() {
    if (playing) { stop(); drawPanel(); return; }
    playing = setInterval(() => step + 1 < tour.steps.length ? walk(tour, step + 1) : (stop(), drawPanel()), 5000);
    drawPanel();
  }

  function partButton(p, note) {
    const b = make("button", { type: "button", onclick: () => choose(p.id) }, p.name);
    b.style.setProperty("--c", `var(--${p.floor})`);
    if (note) b.append(make("small", { textContent: note }));
    return make("li", {}, b);
  }
  function linkList(title, items) {
    return items.length ? [make("h3", { textContent: title }), make("ul", { className: "links" }, ...items)] : [];
  }
  function drawPanel() {
    const box = el("detail"), held = box.contains(document.activeElement) && nameOf(document.activeElement);
    fillPanel(box);
    /* Redrawing removes the button that was just pressed, so give the keyboard its place back. */
    if (held) {
      const same = [...box.querySelectorAll("button")].find(b => nameOf(b) === held && !b.disabled);
      const title = box.querySelector("h2");
      title.tabIndex = -1;
      (same ?? title).focus();
    }
    const words = [...box.querySelectorAll(".where, h2, p")].map(n => n.textContent).filter(Boolean).join(". ");
    if (el("spoken").textContent !== words) el("spoken").textContent = words;
    el("panel").scrollTop = 0;
  }
  const nameOf = b => b.getAttribute("aria-label") ?? (b.textContent === "Pause" ? "Play" : b.textContent);
  function fillPanel(box) {
    box.style.removeProperty("--c");
    if (tour) {
      const s = tour.steps[step], last = tour.steps.length - 1;
      const dots = tour.steps.map((other, i) => {
        const b = make("button", { type: "button", className: i < step ? "past" : i === step ? "now" : "", onclick: () => { stop(); walk(tour, i); } });
        b.setAttribute("aria-label", `Step ${i + 1}: ${other.t}`);
        return b;
      });
      box.replaceChildren(
        make("div", { className: "where", textContent: `${tour.name}, step ${step + 1} of ${last + 1}` }),
        make("h2", { textContent: s.t }), make("p", { textContent: s.b }),
        make("div", { className: "steps" }, ...dots),
        make("div", { className: "walk" },
          make("button", { type: "button", className: "go", textContent: "Back", disabled: !step, onclick: () => { stop(); walk(tour, step - 1); } }),
          make("button", { type: "button", className: "go main", textContent: "Next", disabled: step === last, onclick: () => { stop(); walk(tour, step + 1); } }),
          make("button", { type: "button", className: "go", textContent: playing ? "Pause" : "Play", disabled: step === last && !playing, onclick: play })),
        ...linkList("What happens in this step", s.l.map(id => partButton(link[id].b, `${link[id].a.name}: ${link[id].why}`))));
    } else if (chosen) {
      box.style.setProperty("--c", `var(--${chosen.floor})`);
      box.replaceChildren(
        make("div", { className: "where", textContent: floorOf[chosen.floor].name }),
        make("h2", { textContent: chosen.name }), make("p", { textContent: chosen.does }),
        ...(chosen.state ? [make("p", { className: "state", textContent: states[chosen.state] })] : []),
        ...linkList("Uses, or hands work to", chosen.to.map(l => partButton(l.b, l.why))),
        ...linkList("Gets work from", chosen.from.map(l => partButton(l.a, l.why))),
        make("p"), make("button", { type: "button", className: "go", textContent: "Show everything", onclick: () => choose(null) }));
    } else {
      const key = make("div", { className: "key" }, make("i"), make("span", { textContent: "One part uses another and waits for the answer" }),
        make("i", { className: "signal" }), make("span", { textContent: "A signal: something happened, and the sender moves on" }));
      box.replaceChildren(
        make("h2", { textContent: "One business, drawn as a building" }),
        make("p", { textContent: "Requests come in at the top and work their way down. Companies we depend on float outside the walls, because we don't control them." }),
        make("p", { textContent: "Start with \u201cFollow one order\u201d. Then try \u201cWhen it goes wrong\u201d to see who is told and what waits for a person." }),
        key,
        make("p"), make("p", { className: "where", textContent: `${parts.length} parts and ${links.length} connections` }));
    }
  }

  for (const t of tours) {
    const b = make("button", { type: "button", className: "go", textContent: t.name, onclick: () => { stop(); walk(t, 0); } });
    b.dataset.id = t.id;
    el("tours").append(b);
  }
  el("tours").append(make("button", { type: "button", className: "go", textContent: "Show everything", onclick: () => { choose(null); scene3d?.home(); } }));
  function drawList() {
    const want = el("find").value.trim().toLowerCase();
    el("floors").replaceChildren(...floors.flatMap(f => {
      const found = Object.values(part).filter(p => p.floor === f.id && `${p.name} ${p.does}`.toLowerCase().includes(want));
      if (!found.length) return [];
      const h = make("h3", { textContent: f.name });
      h.style.setProperty("--c", `var(--${f.id})`);
      return [h, make("ul", { className: "links" }, ...found.map(p => partButton(p)))];
    }));
    if (!el("floors").children.length) el("floors").append(make("p", { textContent: "No part matches that." }));
  }
  el("find").addEventListener("input", drawList);
  addEventListener("keydown", e => {
    if (e.target.tagName === "INPUT" || e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === "Escape") choose(null);
    if (tour && e.key === "ArrowRight" && step + 1 < tour.steps.length) { stop(); walk(tour, step + 1); }
    if (tour && e.key === "ArrowLeft" && step) { stop(); walk(tour, step - 1); }
  });
  drawList();
  show();

  function start3d() {
    const T = window.THREE, canvas = el("view"), box = el("scene"), names = el("names");
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const renderer = new T.WebGLRenderer({ canvas, antialias: true });
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    const scene = new T.Scene();
    scene.background = new T.Color(color("night"));
    const camera = new T.PerspectiveCamera(36, 1, 1, 900);
    const orbit = new T.OrbitControls(camera, canvas);
    Object.assign(orbit, { enableDamping: true, dampingFactor: 0.08, minDistance: 20, maxDistance: 420, autoRotate: !calm, autoRotateSpeed: 0.5 });
    scene.add(new T.HemisphereLight(0xffffff, 0x24304a, 1.05));
    const lamp = new T.DirectionalLight(0xffffff, 0.45);
    lamp.position.set(30, 80, 50);
    scene.add(lamp);

    const label = (text, cls, floor) => {
      const s = make("span", { textContent: text, className: cls });
      s.style.setProperty("--c", `var(--${floor})`);
      names.append(s);
      return s;
    };
    for (const f of floors) {
      if (f.y === null) continue;
      const slab = new T.BoxGeometry(WIDTH, 0.5, DEPTH), c = new T.Color(color(f.id));
      const plate = new T.Mesh(slab, new T.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.1, depthWrite: false }));
      const edge = new T.LineSegments(new T.EdgesGeometry(slab), new T.LineBasicMaterial({ color: c, transparent: true, opacity: 0.55 }));
      plate.position.y = edge.position.y = f.y;
      scene.add(plate, edge);
      f.edge = edge;
      f.anchor = new T.Vector3(-WIDTH / 2, f.y + 0.6, DEPTH / 2);
      f.label = label(f.name, "floor", f.id);
    }

    const shapes = {
      people: new T.SphereGeometry(1.25, 24, 16), shop: new T.BoxGeometry(2.6, 1.7, 0.4), door: new T.TorusGeometry(0.95, 0.32, 10, 24),
      flow: new T.CylinderGeometry(1.25, 1.25, 1, 6), work: new T.BoxGeometry(1.6, 1.6, 1.6), data: new T.CylinderGeometry(1.3, 1.3, 1.6, 24), out: new T.IcosahedronGeometry(1.7)
    };
    const all = Object.values(part);
    for (const p of all) {
      p.mesh = new T.Mesh(shapes[p.floor], new T.MeshLambertMaterial({ color: color(p.floor), transparent: true, wireframe: p.state === "off" }));
      p.mesh.position.set(...p.at);
      p.mesh.userData = p;
      p.label = label(p.name, "part", p.floor);
      scene.add(p.mesh);
    }
    for (const l of Object.values(link)) {
      const a = l.a.mesh.position, b = l.b.mesh.position, mid = a.clone().add(b).multiplyScalar(0.5);
      if (Math.abs(a.y - b.y) < 3) mid.y += 2 + a.distanceTo(b) * 0.14; else mid.z += 2.5;
      l.curve = new T.QuadraticBezierCurve3(a, mid, b);
      const line = new T.BufferGeometry().setFromPoints(l.curve.getPoints(28));
      l.line = new T.Line(line, l.kind === "signal" ? new T.LineDashedMaterial({ dashSize: 1, gapSize: 0.7, transparent: true }) : new T.LineBasicMaterial({ transparent: true }));
      if (l.kind === "signal") l.line.computeLineDistances();
      scene.add(l.line);
    }
    /* Three sparks run along every lit connection, in the direction the work moves. */
    const spark = new T.SphereGeometry(0.42, 10, 8), glow = new T.MeshBasicMaterial({ color: color("lamp") });
    const sparks = Array.from({ length: 90 }, () => { const m = new T.Mesh(spark, glow); m.visible = false; scene.add(m); return m; });
    let running = [];

    let stale = true, hover = null, flight = null, touched = false;
    function refresh() {
      const lamp = color("lamp"), quiet = color("out");
      for (const p of all) {
        const lit = !litParts || litParts.has(p);
        p.mesh.material.opacity = lit ? 1 : 0.13;
        p.mesh.scale.setScalar(p === chosen ? 1.5 : 1);
        p.label.classList.toggle("lit", Boolean(litParts?.has(p)));
      }
      for (const l of Object.values(link)) {
        const lit = litLinks?.has(l);
        l.line.material.color.set(lit ? lamp : quiet);
        l.line.material.opacity = litLinks ? (lit ? 1 : 0.04) : 0.24;
      }
      running = litLinks ? [...litLinks].slice(0, 30) : [];
      sparks.forEach((m, i) => { m.visible = i < running.length * 3; });
      stale = true;
    }

    const eye = new T.Vector3(), homeAim = new T.Vector3(0, 5, 0), homeFrom = new T.Vector3(0.42, 0.3, 1).normalize();
    function homeSpot() {
      const reach = Math.max(116, 190 / Math.max(camera.aspect, 0.45));
      return homeAim.clone().addScaledVector(homeFrom, reach);
    }
    function fly(aim, spot) {
      orbit.autoRotate = false;
      touched = true;
      if (calm) { orbit.target.copy(aim); camera.position.copy(spot); stale = true; return; }
      flight = { aim0: orbit.target.clone(), spot0: camera.position.clone(), aim, spot, begun: performance.now() };
    }
    function look(group) {
      if (!group) return;
      const area = new T.Box3().setFromPoints(group.map(p => p.mesh.position));
      const aim = area.getCenter(new T.Vector3()), size = area.getSize(new T.Vector3()).length();
      const from = camera.position.clone().sub(orbit.target).normalize();
      from.y = Math.min(Math.max(from.y, 0.2), 0.45);
      fly(aim, aim.clone().addScaledVector(from.normalize(), Math.max(72, size * 1.4 + 28) / Math.min(1, Math.max(camera.aspect, 0.6))));
    }
    function home() { fly(homeAim.clone(), homeSpot()); touched = false; }

    let w = 1, h = 1;
    function resize() {
      w = box.clientWidth; h = box.clientHeight;
      if (!w || !h) return;
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      if (!touched) { orbit.target.copy(homeAim); camera.position.copy(homeSpot()); }
      stale = true;
    }
    new ResizeObserver(resize).observe(box);

    const screen = at => { eye.copy(at).project(camera); return Math.abs(eye.z) > 1 ? null : [(eye.x + 1) * w / 2, (1 - eye.y) * h / 2]; };
    function placeNames() {
      const taken = [];
      /* Take the first spot that's free. A name that matters is shown even when none is. */
      const put = (s, spots, always) => {
        const sw = s.offsetWidth, sh = s.offsetHeight;
        const inside = spots.map(([x, y]) => [Math.min(Math.max(x, 4), w - sw - 4), y]).filter(([, y]) => y >= 0 && y <= h - sh);
        const free = inside.find(([x, y]) => !taken.some(([a, b, c, d]) => x < a + c + 4 && x + sw + 4 > a && y < b + d + 2 && y + sh + 2 > b));
        const spot = free ?? (always ? inside[0] : null);
        if (!spot) { s.style.visibility = "hidden"; return; }
        taken.push([...spot, sw, sh]);
        s.style.visibility = "visible";
        s.style.transform = `translate(${Math.round(spot[0])}px, ${Math.round(spot[1])}px)`;
      };
      const putPart = (p, always) => {
        const at = screen(p.mesh.position);
        if (!at) { p.label.style.visibility = "hidden"; return; }
        const [x, y] = at, half = p.label.offsetWidth / 2, tall = p.label.offsetHeight;
        const spots = [[x - half, y - 36]];
        if (always) spots.push([x - half, y + 14], [x + 14, y - tall / 2], [x - 2 * half - 14, y - tall / 2], [x - half, y - 60], [x - half, y + 38], [x + 14, y - 36], [x - 2 * half - 14, y - 36], [x + 14, y + 14], [x - 2 * half - 14, y + 14]);
        put(p.label, spots, always);
      };
      const near = (a, b) => camera.position.distanceTo(a.mesh.position) - camera.position.distanceTo(b.mesh.position);
      if (litParts) for (const p of [...litParts].sort((a, b) => (b === chosen) - (a === chosen) || near(a, b))) putPart(p, true);
      for (const f of floors) {
        if (!f.label) continue;
        const at = screen(f.anchor);
        if (at) put(f.label, [[at[0] - f.label.offsetWidth - 10, at[1] - 12]], !litParts); else f.label.style.visibility = "hidden";
      }
      const rank = p => p === hover ? 1 : litParts ? 9 : p.landmark ? 3 : camera.position.distanceTo(p.mesh.position) < 74 ? 4 : 9;
      for (const p of all.filter(p => !litParts?.has(p)).sort((a, b) => rank(a) - rank(b) || near(a, b))) {
        if (rank(p) < 9) putPart(p, false); else p.label.style.visibility = "hidden";
      }
    }

    const ray = new T.Raycaster(), point = new T.Vector2();
    function under(e) {
      const r = canvas.getBoundingClientRect();
      point.set((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2);
      ray.setFromCamera(point, camera);
      return ray.intersectObjects(all.map(p => p.mesh))[0]?.object.userData ?? null;
    }
    let pressed = null;
    canvas.addEventListener("pointerdown", e => { pressed = [e.clientX, e.clientY]; });
    canvas.addEventListener("pointerup", e => {
      const still = pressed && Math.hypot(e.clientX - pressed[0], e.clientY - pressed[1]) < 6, p = still && under(e);
      pressed = null;
      if (p) choose(p.id);
    });
    canvas.addEventListener("pointermove", e => {
      if (pressed || e.pointerType === "touch") return;
      const p = under(e);
      if (p !== hover) { hover = p; canvas.style.cursor = p ? "pointer" : "grab"; stale = true; }
    });
    for (const done of ["pointerup", "pointercancel"]) addEventListener(done, () => { pressed = null; });
    orbit.addEventListener("start", () => { flight = null; orbit.autoRotate = false; touched = true; });
    orbit.addEventListener("change", () => { stale = true; });

    function frame() {
      requestAnimationFrame(frame);
      const now = performance.now();
      if (flight) {
        const t = Math.min(1, (now - flight.begun) / 900), k = t * t * (3 - 2 * t);
        orbit.target.lerpVectors(flight.aim0, flight.aim, k);
        camera.position.lerpVectors(flight.spot0, flight.spot, k);
        if (t === 1) flight = null;
      }
      orbit.update();
      running.forEach((l, i) => {
        for (let n = 0; n < 3; n++) sparks[i * 3 + n].position.copy(l.curve.getPoint(calm ? (n + 1) / 4 : (now / 2400 + n / 3 + i * 0.13) % 1));
      });
      renderer.render(scene, camera);
      if (stale) { placeNames(); stale = false; }
    }
    resize();
    refresh();
    frame();
    return { refresh, look, home };
  }
  /* The 3D library arrives after the page. Until then, and if it never comes, the panel does the job. */
  addEventListener("load", () => {
    try { scene3d = start3d(); if (litParts) scene3d.look([...litParts]); }
    catch (error) { console.error(error); el("view").hidden = true; el("help").hidden = true; el("broken").textContent = "The 3D model couldn't start in this browser. The guided walks and the list of parts still work."; el("broken").hidden = false; }
  });
})();
