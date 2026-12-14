const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

class Node {
  constructor() { this.children=[]; this.value=""; this.style={}; this.handlers={}; }
  append(...children){ this.children.push(...children); }
  replaceChildren(...children){ this.children=children; }
  setAttribute(){}
  addEventListener(event, handler){ this.handlers[event]=handler; }
}

function load(directory, data, ids) {
  const elements = Object.fromEntries(ids.map(key => [key, new Node()]));
  const context = vm.createContext({document:{
    getElementById:id=>elements[id], createElement:()=>new Node()
  }});
  for (const file of [data,"dashboard.js"])
    vm.runInContext(fs.readFileSync(directory+"/"+file,"utf8"),context);
  return elements;
}

const retail = load(".","data/retail.js",["region","channel","period","sales","orders","customers","aov","insight","chart","monthly"]);
assert.equal(retail.orders.textContent,"3,514");
assert.equal(retail.monthly.children.length,12);
retail.period.value="1"; retail.period.handlers.change();
assert.equal(retail.monthly.children.length,3);
assert.notEqual(retail.orders.textContent,"3,514");

const sports = load("./projects/football-operations","data/dashboard-data.js",["team","venue","played","short","rate","ppm","rank","queue"]);
assert.equal(sports.played.textContent,112);
assert.equal(sports.short.textContent,24);
assert.equal(sports.rate.textContent,"23.1%");
sports.team.value="Alder City"; sports.team.handlers.change();
sports.venue.value="Home"; sports.venue.handlers.change();
assert.equal(sports.played.textContent,7);
assert.equal(sports.rank.children.length,1);
console.log("Dashboard rendering and filter events passed in a simulated DOM.");
