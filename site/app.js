(function () {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const el = (tag, cls, text) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = text;
    return node;
  };
  const { score, brand, answers } = window.AUDIT;
  const rate = window.AuditorWilson.rate;
  const engine = Object.keys(score.engines)[0];
  const named = score.engines[engine].named;
  const RUNS = [6, 12, 18, 30, 60, 90, 150, 300, 600, 1200];
  const whole = (v) => Math.round(v) + "%";

  function draw() {
    const n = RUNS[Number($("runs").value)];
    const r = rate((n * named.hits) / named.runs, n);
    const gap = r.high - r.low;
    $("n").textContent = n.toLocaleString("en-IE") + " answers";
    $("runs").setAttribute("aria-valuetext", n + " answers");
    $("hits").textContent = "Named in " + r.hits.toLocaleString("en-IE") + " of " + n.toLocaleString("en-IE") + " answers. The true rate is probably between";
    $("range").textContent = whole(r.low) + " and " + whole(r.high);
    $("means").textContent = gap > 40 ? "That is too wide to act on. You could be nearly invisible, or a favourite."
      : gap > 18 ? "Better, but a small rise or fall next month could still be luck."
      : gap > 9 ? "Now it means something. A big change would show up."
      : "Solid. You can track this month to month.";
    $("band").style.left = r.low + "%";
    $("band").style.width = gap + "%";
    $("dot").style.left = r.percent + "%";
  }
  $("runs").addEventListener("input", draw);
  draw();

  const people = Object.entries(score.rivals[engine]).map(([name, r]) => ({ name, r }));
  people.push({ name: brand.brand.names[0], r: named, me: true });
  people.sort((a, b) => b.r.hits - a.r.hits).forEach(({ name, r, me }) => {
    const row = el("div", me ? "me" : "");
    const track = el("u");
    const range = el("i", "f");
    range.style.left = r.low + "%";
    range.style.width = r.high - r.low + "%";
    const bar = el("i");
    bar.style.left = 0;
    bar.style.width = r.percent + "%";
    track.append(range, bar);
    row.append(el("b", "", name), track, el("span", "num", r.hits + " of " + r.runs));
    $("who").append(row);
  });

  const names = [
    ...(brand.brand.not_names || []).map((t) => [t, null]),
    ...brand.brand.names.map((t) => [t, "b"]),
    ...brand.rivals.flatMap((r) => r.names.map((t) => [t, ""])),
  ];
  const find = new RegExp("(" + names.map(([t]) => t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|") + ")");
  Object.entries(brand.questions).forEach(([id, question]) => {
    const section = el("div", "q");
    section.append(el("h3", "", "“" + question + "”"));
    const cards = el("div", "cards");
    answers.filter((a) => a.question === id).forEach((a) => {
      const card = el("article", "panel");
      const text = el("p");
      let mine = false;
      let other = false;
      a.text.split(find).forEach((bit) => {
        const hit = names.find(([t]) => t === bit);
        if (!hit) return text.append(bit);
        if (hit[1] === null) { other = true; return text.append(bit); }
        if (hit[1] === "b") mine = true;
        text.append(el("mark", hit[1], bit));
      });
      const counted = score.questions[engine][id].in_headline;
      const verdict = el("p", "small " + (mine ? "ok" : "dim"), mine ? (counted ? "Counted: names Tidewell" : "Not counted: the question already names Tidewell") : other ? "Not counted: Tidewell Marine is a different product" : "Tidewell is missing");
      if (!counted) verdict.className = "small dim";
      card.append(text, verdict);
      cards.append(card);
    });
    section.append(cards);
    $("answers").append(section);
  });
  $("raw").textContent = JSON.stringify(score, null, 2);
})();
