import { matchesRound } from './model.mjs';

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
  let count = 0;
  for (const row of rows) {
    const matches = matchesRound(row.dataset, filters);
    if (matches) count++;
    row.hidden = !matches || count > limit;
  }
  $('summary').textContent = count ? `Showing ${Math.min(limit, count)} of ${count} matching rounds, newest first.`
    : 'No rounds match this selection. Try another year or clear the filters.';
  $('more').hidden = count <= limit;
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
