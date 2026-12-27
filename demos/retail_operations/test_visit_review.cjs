// Local test for the pure Sheets custom function. No Google account required.
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const env = vm.createContext({});
const read = file => fs.readFileSync(path.join(__dirname, file), "utf8");
vm.runInContext(read("visit_review.gs"), env);
const table = file => read(file).trimEnd().split(/\r?\n/).slice(1).map(row => row.split(","));
const plan = table("visits/plan.csv");
const preview = (rows, team) => Array.from(env.VISIT_REVIEW(plan, rows, team), row => row[0]);
assert.deepEqual(preview(table("visits/replies/Blue.csv"), "Blue"),
  ["candidate", "candidate", "candidate", "stale", "pending", "unchanged", "wrong_team"]);
assert.deepEqual(preview(table("visits/replies/Gold.csv"), "Gold"),
  ["candidate", "candidate", "candidate", "invalid_date", "candidate", "unknown_site"]);
assert.throws(() => env.VISIT_REVIEW([plan[0], plan[0]], [], "Blue"), /repeated/);
assert.deepEqual(preview([["P001", "V3", "2031-04-04", "2032-02-29"],
  ["P001", "V3", "2031-04-04", "2031-02-29"], ["P001", "V3", "", ""]], "Blue"),
  ["candidate", "invalid_date", "altered_plan"]);
console.log("4 checks passed, including all 13 example rows");
