import { setupReplay } from './replay.mjs';
import { matchesRound, summarize, annualInvitations } from './model.mjs?v=annual';

const $ = id => document.getElementById(id);
const group = $('group'), year = $('year'), number = $('number');
const params = new URLSearchParams(location.search);
group.value = params.get('group') || '';
year.value = params.get('year') || '';
number.value = params.get('round') || '';
const rows = [...document.querySelectorAll('#history tbody tr')];
const size = 20;
let limit = size;

// The chart is also a year picker. Build the buttons once so changing a year
// by keyboard never throws focus back up to the page heading.
const allRecords = rows.map(row => row.dataset);
const format = n => n.toLocaleString('en-CA');
const yearButtons = new Map();
let years = [];
let hoverYear = '';
function yearText(row) {
  return row.year+' · '+format(row.invitations)+' invitations · '+format(row.rounds)+(row.rounds===1?' round':' rounds');
}
function showYear() {
  const target = hoverYear || year.value;
  const point = years.find(item => item.year === target);
  const full = years.reduce((total,row) => total+row.invitations,0);
  $('year-readout').textContent = point ? yearText(point) : 'All years · '+format(full)+' invitations';
}
function selectYear(value) {
  hoverYear = '';
  year.value = value;
  update();
}
for (const {year:key} of annualInvitations(allRecords,{group:'',number:''})) {
  const button=document.createElement('button');
  button.type='button';
  const track=document.createElement('span');
  const bar=document.createElement('i');
  track.append(bar);
  const label=document.createElement('span');
  label.textContent=key;
  button.append(track,label);
  button.addEventListener('click', () => selectYear(year.value===key ? '' : key));
  for (const name of ['focus','pointerenter']) {
    button.addEventListener(name, () => { hoverYear=key; showYear(); });
  }
  for (const name of ['blur','pointerleave']) {
    button.addEventListener(name, () => { hoverYear=''; showYear(); });
  }
  yearButtons.set(key,{button,bar});
  $('year-bars').append(button);
}
$('all-years').onclick=()=>selectYear('');
function annualChart(filters) {
  years=annualInvitations(allRecords,filters);
  const peak=Math.max(...years.map(row=>row.invitations),0);
  const max=peak || 1;
  $('chart-scale').textContent=peak ? 'Scale 0–'+format(peak) : 'No invitations';
  for (const item of years) {
    const {button,bar}=yearButtons.get(item.year);
    button.disabled=!item.rounds && item.year!==year.value;
    button.setAttribute('aria-label',yearText(item));
    button.setAttribute('aria-pressed',String(item.year===year.value));
    bar.style.height=100*item.invitations/max+'%';
  }
  $('all-years').setAttribute('aria-pressed',String(!year.value));
  $('chart-scope').textContent=group.selectedOptions[0]?.textContent || 'All round types';
  showYear();
  // An exact number has only one possible match. Keep its record in view.
  $('annual').hidden=Boolean(number.value.trim());
  $('history').classList.toggle('narrowed', Boolean(group.value || year.value || number.value.trim()));
}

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
  annualChart(filters);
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

setupReplay(allRecords, group.value);
