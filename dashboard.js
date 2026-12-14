"use strict";
const currency = new Intl.NumberFormat("en-GB", {style:"currency", currency:"GBP"});
const integer = new Intl.NumberFormat("en-GB");
const months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const money = pence => currency.format(pence / 100);
const get = id => document.getElementById(id);

function summarize(rows, region, channel, quarter) {
  const monthly = new Map();
  const unique = new Set();
  let sales = 0, orders = 0;
  for (const [month, r, c, pence, count, customers] of rows) {
    if ((region && r !== region) || (channel && c !== channel) ||
        (quarter && Math.ceil(Number(month.slice(5)) / 3) !== Number(quarter))) continue;
    const item = monthly.get(month) || {month, pence:0, count:0};
    item.pence += pence; item.count += count; monthly.set(month, item);
    sales += pence; orders += count;
    for (const customer of customers) unique.add(customer);
  }
  return {sales,orders,customers:unique.size,monthly:[...monthly.values()].sort((a,b)=>a.month.localeCompare(b.month))};
}

function render() {
  const s = summarize(RETAIL,get("region").value,get("channel").value,get("period").value);
  get("sales").textContent = money(s.sales);
  get("orders").textContent = integer.format(s.orders);
  get("customers").textContent = integer.format(s.customers);
  get("aov").textContent = s.orders ? money(s.sales / s.orders) : "—";
  const max = Math.max(0,...s.monthly.map(m=>m.pence));
  const peak = s.monthly.find(m=>m.pence === max);
  const label = m => months[Number(m.slice(5))-1];
  get("insight").textContent = peak ? `Highest sales in this selection: ${label(peak.month)} (${money(max)}).` : "No orders match the selection.";
  get("chart").replaceChildren();
  get("monthly").replaceChildren();
  for (const m of s.monthly) {
    const item = document.createElement("li");
    item.setAttribute("aria-label", `${label(m.month)}: ${money(m.pence)}`);
    const bar = document.createElement("span");
    bar.className = m.pence === max ? "bar peak" : "bar";
    bar.style.height = `${max ? Math.round(m.pence/max*100) : 0}%`;
    bar.title = money(m.pence);
    const tag = document.createElement("span");
    tag.textContent = label(m.month);
    item.append(bar,tag); get("chart").append(item);
    const row = document.createElement("tr");
    for (const value of [label(m.month),money(m.pence),integer.format(m.count)]) {
      const cell = document.createElement("td");
      cell.textContent = value; row.append(cell);
    }
    get("monthly").append(row);
  }
}
if (typeof document !== "undefined") {
  for (const id of ["region","channel","period"]) get(id).addEventListener("change",render);
  render();
}
if (typeof module !== "undefined") module.exports = {summarize};
