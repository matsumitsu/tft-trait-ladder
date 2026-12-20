const $ = id => document.getElementById(id);
let UNITS = {}, DATA;

function unitEl(id, emblems, twoStar) {
  const u = UNITS[id];
  const d = document.createElement("div");
  d.className = "u";
  const icon = document.createElement("div");
  icon.className = "icon c" + u.cost;
  const img = new Image();
  img.src = `icons/${id}.webp`; img.alt = u.ja;
  img.onerror = () => { icon.textContent = u.ja.slice(0, 3); };
  icon.appendChild(img);
  d.appendChild(icon);
  const em = emblems.filter(e => e.unit === id).map(e => e.emblem);
  if (em.length) { const b = document.createElement("span"); b.className = "badge"; b.textContent = em.join("+"); d.appendChild(b); }
  if (twoStar === id) { const s = document.createElement("span"); s.className = "star"; s.textContent = "★2"; d.appendChild(s); }
  d.append(u.ja);
  d.title = `${u.ja} (${u.cost}) ${u.traits.join(" / ")}`;
  return d;
}

function render() {
  const sc = DATA.scenarios.find(s => s.id === $("scenario").value);
  const emb = $("emblem").value, q = $("unit").value.trim();
  const comps = sc.comps.filter(c =>
    (!emb || c.emblems.some(e => e.emblem === emb)) &&
    (!q || c.units.some(id => UNITS[id].ja.includes(q) || id.toLowerCase().includes(q.toLowerCase()))));
  $("count").textContent = `${comps.length} / ${sc.comps.length} 件`;
  const list = $("list");
  list.innerHTML = "";
  for (const c of comps.slice(0, 300)) {
    const box = document.createElement("div");
    box.className = "comp";
    const units = document.createElement("div");
    units.className = "units";
    c.units.forEach(id => units.appendChild(unitEl(id, c.emblems, c.twoStar)));
    const traits = document.createElement("div");
    traits.className = "traits";
    traits.innerHTML = `<span class="t">${c.traits.length}特性</span>` + c.traits.map(t => `<span class="t">${t.name} <b>${t.count}</b></span>`).join("");
    const code = document.createElement("div");
    code.className = "code";
    const btn = document.createElement("button");
    btn.textContent = "コピー";
    btn.onclick = async () => { await navigator.clipboard.writeText(c.teamCode); btn.textContent = "コピーしました"; setTimeout(() => btn.textContent = "コピー", 1200); };
    code.append(btn, c.teamCode);
    const notes = ["エンブレム: " + c.emblems.map(e => `${e.emblem} → ${UNITS[e.unit].ja}`).join("、")];
    if (c.twoStar) notes.push(`K/DA発動のため ${UNITS[c.twoStar].ja} を★2に`);
    if (c.codeOmits.length) notes.push("コードに含まれないユニット: " + c.codeOmits.map(id => UNITS[id].ja).join("、"));
    const n = document.createElement("div"); n.className = "note"; n.textContent = notes.join(" ／ ");
    box.append(units, traits, code, n);
    list.appendChild(box);
  }
  if (comps.length > 300) list.insertAdjacentHTML("beforeend", `<p class="note">先頭300件を表示中。エンブレムやユニットで絞り込んでください。</p>`);
}

(async () => {
  const [units, comps] = await Promise.all([fetch("data/units.json").then(r => r.json()), fetch("data/comps.json").then(r => r.json())]);
  units.units.forEach(u => UNITS[u.id] = u);
  DATA = comps;
  for (const s of DATA.scenarios) $("scenario").add(new Option(`${s.title}（${s.comps.length}件）`, s.id));
  const embs = [...new Set(DATA.scenarios.flatMap(s => s.comps.flatMap(c => c.emblems.map(e => e.emblem))))].sort();
  embs.forEach(e => $("emblem").add(new Option(e, e)));
  ["scenario", "emblem"].forEach(id => $(id).onchange = render);
  $("unit").oninput = render;
  render();
})();
