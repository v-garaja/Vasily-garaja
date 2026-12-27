/**
 * Preview visit edits in Google Sheets. Pass two ranges without headers.
 * Example: =VISIT_REVIEW(Plan!A2:D11,Blue!A2:D8,"Blue")
 * Use ISO dates as plain text in both ranges. This function only reads its arguments.
 * The Python merge checks all teams together and makes the final decision.
 * @customfunction
 */
function VISIT_REVIEW(plan, edits, team) {
  const index = new Map();
  for (const [site, owner, version, original] of plan) {
    if (!site || index.has(site)) throw new Error("Missing or repeated site");
    index.set(site, {owner, version, original});
  }
  return edits.map(([site, version, planned, requested]) => {
    const row = index.get(site);
    if (!row) return ["unknown_site"];
    if (row.owner !== team) return ["wrong_team"];
    if (row.version !== version) return ["stale"];
    if (row.original !== planned) return ["altered_plan"];
    if (requested === "") return ["pending"];
    if (typeof requested !== "string" || !/^[0-9]{4}-[0-9]{2}-[0-9]{2}$/.test(requested)
        || requested.startsWith("0000-")) return ["invalid_date"];
    const day = new Date(requested + "T00:00:00Z");
    if (Number.isNaN(day.getTime()) || day.toISOString().slice(0, 10) !== requested) return ["invalid_date"];
    return [requested === planned ? "unchanged" : "candidate"];
  });
}
