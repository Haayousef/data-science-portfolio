"use strict";
const get = id => document.getElementById(id);
const isShort = row => row.rest_days !== null && row.rest_days <= 3;

function summarize(rows, team = "", venue = "") {
  const filtered = rows.filter(r => (!team || r.team === team) && (!venue || r.venue === venue));
  const known = filtered.filter(r => r.rest_days !== null).length;
  const short = filtered.filter(isShort).sort((a,b) =>
    a.rest_days - b.rest_days || b.prior_14 - a.prior_14 ||
    a.match_date.localeCompare(b.match_date) || a.team.localeCompare(b.team));
  const counts = new Map(filtered.map(r => [r.team,0]));
  for (const r of short) counts.set(r.team, counts.get(r.team) + 1);
  return { played: filtered.length, short: short.length, rate: known ? short.length / known : null,
    ppm: filtered.length ? filtered.reduce((acc,r) => acc + r.points, 0)/filtered.length : null,
    ranked: [...counts].sort((a,b) => b[1]-a[1] || a[0].localeCompare(b[0])), queue: short };
}

function el(name, text) {
  const node = document.createElement(name);
  if (text !== undefined) node.textContent = text;
  return node;
}

function render() {
  const s = summarize(FIXTURES,get("team").value,get("venue").value);
  get("played").textContent = s.played;
  get("short").textContent = s.short;
  get("rate").textContent = s.rate === null ? "—" : (s.rate * 100).toFixed(1) + "%";
  get("ppm").textContent = s.ppm === null ? "—" : s.ppm.toFixed(2);
  const max = Math.max(1,...s.ranked.map(x => x[1]));
  get("rank").replaceChildren(...s.ranked.map(([team,n]) => {
    const row = el("li"); const track = el("span"); const bar = el("span");
    track.className = "track"; track.setAttribute("aria-hidden","true");
    bar.className = "fill"; bar.style.width = (100*n/max) + "%";
    track.append(bar); row.append(el("span",team),track,el("strong",n)); return row;
  }));
  get("queue").replaceChildren(...s.queue.slice(0,6).map(r => {
    const row = el("tr"); const team = el("td", r.team);
    const opponent = el("span",r.venue + " vs " + r.opponent);
    opponent.className = "meta"; team.append(opponent);
    row.append(team,el("td",r.match_date.slice(5)),el("td",r.rest_days + "d"),el("td",r.prior_14));
    return row;
  }));
  if (!s.queue.length) {
    const row=el("tr"); const cell=el("td","No short turnarounds in this selection."); cell.colSpan=4;
    row.append(cell); get("queue").append(row);
  }
}
if (typeof document !== "undefined") {
  for (const name of [...new Set(FIXTURES.map(r=>r.team))].sort()) {
    const option = el("option",name); option.value = name; get("team").append(option);
  }
  for (const id of ["team","venue"]) get(id).addEventListener("change",render);
  render();
}
if (typeof module !== "undefined") module.exports = {summarize};
