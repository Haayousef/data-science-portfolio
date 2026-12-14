const assert = require("node:assert/strict");
const {summarize} = require("../dashboard.js");
const rows = [
  ["2025-01","North","Online",1500,2,[1,2]],
  ["2025-01","North","Store",2200,1,[1]],
  ["2025-04","South","Online",200,1,[3]]
];
assert.deepEqual(summarize(rows,"","","1"),{
  sales:3700,orders:3,customers:2,monthly:[{month:"2025-01",pence:3700,count:3}]
});
assert.equal(summarize(rows,"South","Online","2").sales,200);
assert.equal(summarize(rows,"South","Store","2").orders,0);
assert.equal(summarize(rows,"","","").customers,3);
console.log("Dashboard filter and metric assertions passed.");
