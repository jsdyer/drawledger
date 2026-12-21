import {compareRounds, sample} from './replay-model.mjs';

const $ = id => document.getElementById('replay-' + id);
function make(tag, text = '', className = '') {
  const el = document.createElement(tag);
  el.textContent = text;
  el.className = className;
  return el;
}

function showRow(r, max) {
  const entry = make('li', '', r.result);
  const round = make('a', 'Round #' + r.round);
  round.href = './rounds/' + r.round + '/';
  const date = make('span', r.date);
  const mark = make('span', '', 'replay-mark');
  mark.setAttribute('aria-hidden', 'true');
  const bar = make('i');
  bar.style.width = 50 * Math.abs(r.gap) / (max || 1) + '%';
  mark.append(bar);
  const difference = r.gap ? Math.abs(r.gap) + ' ' + r.result : 'Tied';
  const source = make('a', 'IRCC instructions');
  source.href = r.source;
  source.setAttribute('aria-label', 'IRCC instructions for round ' + r.round);
  entry.append(round, date, make('span', 'Cut-off ' + r.score), mark, make('strong', difference), source);
  if (r.result === 'tied') {
    entry.append(make('p', r.tie
      ? 'At this cut-off, profile submission time broke the tie. IRCC lists ' + r.tie + '.'
      : 'No tie-break time is given in the saved IRCC record. Check the original instructions.'));
  }
  return entry;
}

export function setupReplay(records, initialGroup) {
  const pane = document.getElementById('replay');
  const group = $('group'), score = $('score'), period = $('period');
  const start = $('start'), end = $('end');
  const hasExample = records.some(r => r.group === sample.group);
  $('example').hidden = !hasExample;
  function render() {
    const custom = period.value === 'dates';
    $('dates').hidden = !custom;
    const result = compareRounds(records, {
      group:group.value, score:score.value.trim(), period:period.value,
      start:start.validity.valid ? start.value : '', end:end.validity.valid ? end.value : ''
    });
    const {rows, count, max, error} = result;
    $('minus').disabled = Boolean(error) || Number(score.value) < 5;
    $('plus').disabled = Boolean(error) || Number(score.value) > 1195;
    $('list').replaceChildren();
    $('results').hidden = Boolean(error);
    $('hint').textContent = 'Compare past cut-offs';
    if (error) {
      $('message').textContent = error;
      return;
    }
    const total = rows.length + (rows.length === 1 ? ' draw' : ' draws');
    const dates = rows.length === 1 ? rows[0].date : rows.at(-1).date + ' to ' + rows[0].date;
    const summary = Object.entries(count).map(([key,n]) => n + ' ' + key).join(' · ');
    $('message').textContent = group.selectedOptions[0].textContent + ' · ' + dates + ' · ' + total;
    $('totals').replaceChildren(...Object.entries(count).map(([key,n]) => {
      const text = make('span', ' ' + key, key);
      text.prepend(make('b', String(n)));
      return text;
    }));
    $('hint').textContent = 'CRS ' + Number(score.value) + ' · ' + total;
    $('scale').textContent = 'CRS ' + Number(score.value) + ' minus each cut-off. ' +
      (max ? 'The centre is zero. Each side spans ' + max + (max === 1 ? ' point.' : ' points.') : 'Every score ties.');
    $('message').append(make('span', ' · ' + summary, 'replay-sr'));
    $('list').append(...rows.map(r => showRow(r, max)));
  }

  function setDates() {
    const available = records.filter(r => r.group === group.value);
    start.value = available.at(-1)?.date || '';
    end.value = available[0]?.date || '';
  }
  function example() {
    group.value = sample.group;
    score.value = sample.score;
    period.value = sample.period;
    start.value = sample.start;
    end.value = sample.end;
    render();
  }
  group.addEventListener('change', () => {setDates(); render();});
  period.addEventListener('change', render);
  for (const input of [score,start,end]) input.addEventListener('input', render);
  for (const [control,delta] of [['minus',-5],['plus',5]]) {
    $(control).onclick = () => {score.value = String(Number(score.value) + delta); render();};
  }
  $('example').onclick = example;
  if (!initialGroup && hasExample) example();
  else {
    if (initialGroup) group.value = initialGroup;
    setDates();
    render();
  }
  pane.hidden = false;
  function followLink() {
    if (location.hash === '#replay') {
      pane.open = true;
      pane.scrollIntoView({block:'start'});
    }
  }
  window.addEventListener('hashchange', followLink);
  followLink();
}
