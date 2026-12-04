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
