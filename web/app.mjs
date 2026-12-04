import { matchesRound, summarize } from './model.mjs';

const $ = id => document.getElementById(id);
const group = $('group'), year = $('year'), number = $('number');
const params = new URLSearchParams(location.search);
group.value = params.get('group') || '';
year.value = params.get('year') || '';
number.value = params.get('round') || '';
const rows = [...document.querySelectorAll('#history tbody tr')];
const size = 20;
let limit = size;

function render() {
  const filters = {group: group.value, year: year.value, number: number.value};
  const matching = [];
  let count = 0;
  for (const row of rows) {
    const matches = matchesRound(row.dataset, filters);
    if (matches) { count++; matching.push(row); }
    row.hidden = !matches || count > limit;
  }
  $('summary').textContent = count ? `Showing ${Math.min(limit, count)} of ${count} matching rounds, newest first.`
    : 'No rounds match this selection. Try another year or clear the filters.';
  chart(matching);
  $('more').hidden = count <= limit;
}

function chart(matches) {
  const stats=summarize(matches.map(r=>r.dataset));
  $('patterns').hidden=!stats;
  $('bars').replaceChildren();
  if (!stats) return;
  const n=v=>Number(v).toLocaleString('en-CA');
  const shown=matches.slice(0,8);
  $('pattern-title').textContent=n(stats.invitations)+' invitations across '+n(matches.length)+' matching '+(matches.length===1?'draw':'draws');
  $('pattern-note').textContent=(stats.mixed?'These draws cover different groups. Pick one round type before interpreting changes in scores. ':'')+
    'Cut-offs '+(stats.low===stats.high?'were '+stats.low:'ranged from '+stats.low+' to '+stats.high)+
    ' points. The chart shows '+shown.length+' recent '+(shown.length===1?'match':'matches')+
    '. Each column starts at zero and scales to its largest matching value. An invitation lets someone apply. Approval is a separate decision.';
  for (const row of shown) {
    const entry=document.createElement('a');
    entry.href=row.querySelector('a').href;
    const title=document.createElement('span');
    title.textContent=row.cells[1].textContent+' · #'+row.dataset.round+' · '+row.cells[2].textContent;
    entry.append(title);
    for (const [value,max,unit] of [[row.dataset.score,stats.high,'CRS points'],[row.dataset.invited,stats.largest,'invited']]) {
      const cell=document.createElement('span'),bar=document.createElement('i');
      cell.textContent=n(value)+' '+unit;
      bar.style.width=(max?100*Number(value)/max:0)+'%';
      cell.append(bar);entry.append(cell);
    }
    $('bars').append(entry);
  }
}

function update() {
  limit = size;
  const url = new URL(location.href);
  for (const [key, value] of [['group', group.value], ['year', year.value], ['round', number.value.trim()]]) {
    if (value) url.searchParams.set(key, value);
    else url.searchParams.delete(key);
  }
  history.replaceState(null, '', url);
  render();
}

$('filters').hidden = false;
group.addEventListener('change', update);
year.addEventListener('change', update);
number.addEventListener('input', update);
$('clear').addEventListener('click', () => {
  group.value = year.value = number.value = '';
  update();
});
$('more').addEventListener('click', () => { limit += size; render(); });
render();
