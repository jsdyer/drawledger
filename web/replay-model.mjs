// A hypothetical comparison, not an Express Entry profile or eligibility test.
export const sample = {
  group:'french-language-proficiency-2026-version-2', score:'410',
  period:'dates', start:'2026-10-16', end:'2026-12-16'
};

export function compareRounds(records, {group, score, period, start, end}) {
  if (!/^\d{1,4}$/.test(score) || Number(score) > 1200)
    return {error:'Enter a whole number from 0 to 1,200 for this replay.'};
  if (!group) return {error:'Choose an exact category and version.'};
  if (period === 'dates' && (!start || !end || start > end))
    return {error:'Choose both dates with the start on or before the end.'};
  // The collector orders equal dates by the official round identifier, newest first.
  const inGroup = records.filter(r => r.group === group);
  const selected = period === 'dates' ? inGroup.filter(r => start <= r.date && r.date <= end)
    : period === 'all' ? inGroup : inGroup.slice(0, Number(period));
  if (!selected.length) return {error:'No draws for this exact label in the selected period. Try its full history.'};
  const count = {above:0, tied:0, below:0};
  const rows = selected.map(record => {
    const gap = Number(score) - Number(record.score);
    const result = gap > 0 ? 'above' : gap < 0 ? 'below' : 'tied';
    count[result]++;
    return {...record, gap, result};
  });
  return {rows, count, max:Math.max(...rows.map(r => Math.abs(r.gap)))};
}
