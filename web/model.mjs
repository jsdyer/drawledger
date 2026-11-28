export function matchesRound(row, {group, year, number}) {
  const query = number.trim().toLowerCase().replace(/^#/, '');
  return (!group || row.group === group) && (!year || row.year === year)
    && (!query || row.round === query);
}
