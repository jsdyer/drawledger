export function matchesRound(row, {group, year, number}) {
  const query = number.trim().toLowerCase().replace(/^#/, '');
  return (!group || row.group === group) && (!year || row.year === year)
    && (!query || row.round === query);
}

export function summarize(records) {
  if (!records.length) return null;
  const scores=records.map(r=>Number(r.score));
  const counts=records.map(r=>Number(r.invited));
  return {
    low:Math.min(...scores), high:Math.max(...scores),
    invitations:counts.reduce((a,b)=>a+b,0),
    largest:Math.max(...counts),
    mixed:new Set(records.map(r=>r.group)).size>1
  };
}

// Keep the full year axis when selecting a year. Split rounds remain separate.
export function annualInvitations(records, {group, number}) {
  const years = new Map();
  for (const record of records) {
    if (!years.has(record.year)) years.set(record.year, {year:record.year, invitations:0, rounds:0});
    if (!matchesRound(record, {group, year:'', number})) continue;
    const entry = years.get(record.year);
    entry.invitations += Number(record.invited);
    entry.rounds++;
  }
  return [...years.values()].sort((a,b) => Number(a.year)-Number(b.year));
}
