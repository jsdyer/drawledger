"""Render dated IRCC decisions and histories for each exact source category."""
from collections import defaultdict
from datetime import date
from html import escape as e
import json
import re
from urllib.parse import urlencode

OVERVIEW = "https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/rounds-invitations.html"
TERMS = "https://www.canada.ca/en/transparency/terms.html"


def slug(group):
    return re.sub(r"[^a-z0-9]+", "-", group.lower()).strip("-")


def stat(value, label):
    return f'<div class="stat"><strong>{e(str(value))}</strong><span>{label}</span></div>'


def comparison(row, older, prefix):
    if not older:
        return "This is the first round with this exact IRCC label in the published history."
    delta = row["score"] - older["score"]
    days = (date.fromisoformat(row["date"]) - date.fromisoformat(older["date"])).days
    movement = f'{abs(delta)} {"point" if abs(delta) == 1 else "points"} {"higher" if delta > 0 else "lower"}' if delta else "unchanged"
    return (f'The CRS cut-off was {movement} compared with <a href="{prefix}{older["number"]}/">'
            f'round {older["number"]}</a>, held {days} days earlier under the same IRCC label.')


def round_card(row, older, prefix):
    tie = ('IRCC used the profile submission time to break ties at the lowest invited score. '
           f'Its published tie-break was <strong>{e(row["tie"])}</strong>.' if row["tie"] else
           'The IRCC history provides no tie-break time for this round.')
    return (f'<div class="stats">{stat(row["score"], "CRS cut-off")}{stat(format(row["invitations"], ","), "invitations issued")}</div>'
            f'<p>{comparison(row, older, prefix)}</p><p>{tie}</p>'
            f'<p><a href="{e(row["source"])}">Read IRCC’s instructions for round {row["number"]}</a></p>')


def table(rows, prefix, *, replay=False):
    body = []
    for r in rows:
        fields = (f' data-date="{r["date"]}" data-tie="{e(r["tie"])}" data-source="{e(r["source"])}"' if replay else "")
        body.append(f'<tr{fields} data-group="{slug(r["group"])}" data-year="{r["date"][:4]}" data-round="{r["number"]}" data-score="{r["score"]}" data-invited="{r["invitations"]}">'
                    f'<td><a href="{prefix}{r["number"]}/">#{r["number"]}</a></td><td>{r["date"]}</td>'
                    f'<td>{e(r["group"])}</td><td>{r["score"]}</td><td>{r["invitations"]:,}</td></tr>')
    return ('<div class="tabwrap"><table><thead><tr><th>Round</th><th>Date</th><th>Round type</th>'
            '<th>CRS cut-off</th><th>Invited</th></tr></thead><tbody>' + "".join(body) + '</tbody></table></div>')


def group_list(groups, prefix):
    items = []
    for group, rows in sorted(groups.items()):
        items.append(f'<li><a href="{prefix}type-{slug(group)}/">{e(group)}</a> · {len(rows)} rounds</li>')
    return '<ul class="listing">' + ''.join(items) + '</ul>'


def pages(directory):
    rows = json.loads((directory / "rounds.json").read_text())
    edition = json.loads((directory / "edition.json").read_text())
    if edition["count"] != len(rows) or edition["end"] != rows[0]["date"] or edition["start"] != rows[-1]["date"]:
        raise ValueError("Edition disagrees with round archive")
    groups = defaultdict(list)
    for row in rows:
        groups[row["group"]].append(row)
    if len({slug(g) for g in groups}) != len(groups):
        raise ValueError("Category URL collision")
    next_older = {r["number"]: past for records in groups.values() for r, past in zip(records, records[1:] + [None])}
    context = (f'<section id="definitions"><h2>What the numbers mean</h2><p>CRS is the Comprehensive Ranking System. The cut-off is '
               'the score of the lowest-ranked person invited in that specific round. Invitations are invitations '
               'to apply for permanent residence. Each round can have different eligibility criteria.</p>'
               '<p>Canada uses Express Entry to manage applications for permanent residence. '
               'In each draw, it invites a group of candidates to apply. Canada ranks candidates using the CRS. '
               'At the cut-off, the time someone submitted their profile can matter.</p>'
               '<p>Category versions follow the labels of Immigration, Refugees and Citizenship Canada (IRCC). Compare rounds with the same label, and read the instructions '
               'for eligibility at the time. Historical cut-offs cannot predict the next invitation.</p>'
               f'<p>Source checked {edition["retrieved"]}. <a href="{OVERVIEW}">How IRCC conducts rounds</a> · '
               f'<a href="{TERMS}">Government of Canada terms</a> · '
               '<a href="/processinghistory/">Explore IRCC processing time history</a>.</p>'
               '<p class="note">Selections stay in your browser. The source and sharing links are optional.</p></section>')
    new = rows[0]
    new_group = e(new["group"])
    biggest = max(rows, key=lambda r: r["invitations"])
    common = max(groups, key=lambda g: len(groups[g]))
    hero = (f'<section class="latest" id="latest"><h2>Latest draw in the archive</h2>'
            f'<div class="round-stamp">#{new["number"]} · {new["date"]}</div>'
            f'<h3>{new_group}</h3>'
            f'<div class="stats">{stat(format(new["invitations"], ","), "people invited")}{stat(new["score"], "CRS cut-off")}</div>'
            f'<p>{comparison(new, next_older[new["number"]], "./rounds/")}</p>'
            f'<div class="next-links"><a href="./rounds/{new["number"]}/">Tie-break and official instructions</a>'
            f'<a href="?group={slug(new["group"])}#history">Explore this round type</a></div></section>')
    starters = (f'<nav class="starters" aria-label="Explore draw history">'
                f'<a href="?group={slug(common)}#history">Compare the most frequent type<small>{e(common)}</small></a>'
                f'<a href="./rounds/{biggest["number"]}/">Which draw invited the most people?<small>{biggest["invitations"]:,} invitations · {biggest["date"]}</small></a>'
                f'<a href="./rounds/{rows[-1]["number"]}/">Go back to the first published draw<small>{rows[-1]["date"]}</small></a></nav>')
    options = ''.join(f'<option value="{slug(g)}">{e(g)}</option>' for g in sorted(groups))
    years = ''.join(f'<option>{v}</option>' for v in sorted({r["date"][:4] for r in rows}, reverse=True))
    annual = (f'<div id="annual" hidden><div class="chart-head"><h3>Invitations by year</h3>'
              '<button type="button" id="all-years">All years</button></div>'
              '<p id="chart-scope"></p><div class="axis"><span>Invitations</span><span id="chart-scale"></span></div><div id="year-bars" role="group" aria-label="Filter rounds by year"></div>'
              '<p id="year-readout"></p><p class="coverage">Choose a bar to filter the rounds. '
              f'Archive from {edition["start"]} to {edition["end"]}.</p></div>')
    replay = f"""
<details id="replay" hidden>
  <summary><strong>Replay a CRS score</strong><span id="replay-hint">Compare past cut-offs</span></summary>
  <div class="replay-sheet">
    <div class="replay-top">
      <h3>Would five points change the comparison?</h3>
      <button type="button" id="replay-example">Try 410 · French-language draws</button>
    </div>
    <p>Choose one exact IRCC label. These controls are separate from the archive filters below.
    The hypothetical score stays in this tab and out of the URL.</p>
    <div class="replay-controls">
      <label>Draw category and version<select id="replay-group">{options}</select></label>
      <label>Period<select id="replay-period">
        <option value="4">Last 4 rounds</option><option value="8">Last 8 rounds</option>
        <option value="12">Last 12 rounds</option><option value="all">Full history</option>
        <option value="dates">Custom dates</option>
      </select></label>
      <div class="replay-step"><label for="replay-score">Hypothetical CRS score</label>
        <div><button type="button" id="replay-minus" aria-label="Subtract five points">−5</button>
        <input type="text" inputmode="numeric" autocomplete="off" id="replay-score" value="410" aria-describedby="replay-message">
        <button type="button" id="replay-plus" aria-label="Add five points">+5</button></div>
      </div>
    </div>
    <div id="replay-dates" hidden>
      <label>From<input id="replay-start" type="date" min="{edition['start']}" max="{edition['end']}"></label>
      <label>Through<input id="replay-end" type="date" min="{edition['start']}" max="{edition['end']}"></label>
    </div>
    <p id="replay-message" role="status"></p>
    <div id="replay-results" hidden>
      <div id="replay-totals"></div>
      <p id="replay-scale"></p>
      <ol id="replay-list"></ol>
    </div>
    <p class="note">IRCC archive checked {edition["retrieved"]}. This compares cut-offs only.
    It cannot establish eligibility, presence in the pool, an invitation or the next draw.
    <a href="{OVERVIEW}">Read how IRCC conducts rounds</a>.</p>
  </div>
</details>"""
    filters = ('<section id="history"><div class="section-head"><h2>Explore past draws</h2>'
               '<nav><a href="#latest">Latest draw</a><a href="#draw-list">Table</a>'
               '<a href="#definitions">Definitions</a></nav></div>' + replay + '<div class="controls" id="filters" hidden>'
               f'<label>Round type<select id="group"><option value="">All round types</option>{options}</select></label>'
               f'<label>Year<select id="year"><option value="">All years</option>{years}</select></label>'
               '<label>Round number<input id="number" type="search" placeholder="e.g. 91a" maxlength="12"></label>'
               '<button id="clear" type="button">Clear filters</button></div>'
               f'<p id="summary" aria-live="polite">{len(rows)} published rounds, newest first.</p>'
               + '<div class="spread">' + annual + hero
               + '<div id="patterns" hidden><h3 id="pattern-title"></h3><p id="pattern-note"></p><div id="bars"></div></div></div>'
               + starters + '<h3 id="draw-list">Round details</h3>'
               + '<p>Choose a round type to follow the same program or category over time. '
               'Open a round number for the rules in effect that day.</p>'
               + table(rows, "./rounds/", replay=True) + '<button type="button" id="more" hidden>Show more rounds</button>'
               '<p><a href="./rounds/">Browse every round and category history</a></p></section>')
    yield "", "Express Entry draw history", "Express Entry draw history and CRS cut-offs", (
        "Explore Canadian invitations to apply for permanent residence. Compare round types, invitations and CRS cut-offs."), filters + context
    yield "rounds/", "Express Entry rounds and categories", "Canadian Express Entry rounds by category and date", (
        f'Browse {len(rows)} IRCC decisions from {edition["start"]} to {edition["end"]}. Each record links to its ministerial instructions.'), (
        '<section><h2>Browse by round type</h2>' + group_list(groups, "./") + '</section><section><h2>All rounds</h2>'
        + table(rows, "./") + '</section>')
    for group, records in sorted(groups.items()):
        title = f"{group} Express Entry draw history"
        latest = records[0]
        open_query = "?" + urlencode({"group": slug(group)}) + "#history"
        body = (f'<section class="hero"><h2>Latest in this round type · {latest["date"]}</h2>'
                + round_card(latest, next_older[latest["number"]], "../")
                + f'<a href="../../?group={slug(group)}#replay">Replay a score in this category</a>' + '</section><section><h2>All rounds with this label</h2>'
                + table(records, "../") + f'<p><a href="../../{open_query}">Filter this history in Draw Ledger</a> · '
                '<a href="../">All round types</a></p></section>' + context)
        yield "rounds/type-" + slug(group) + "/", title, title, (
            f'{len(records)} IRCC rounds carry this exact label. The most recent cut-off was {latest["score"]} on {latest["date"]}.'), body
    for row in rows:
        n = row["number"]
        title = f'Express Entry draw {n} · {row["date"]}'
        body = (f'<section class="hero"><h2>{e(row["group"])}</h2>' + round_card(row, next_older[n], "../") + '</section>'
                f'<section><h2>Explore the history</h2><p><a href="../type-{slug(row["group"])}/">See all {e(row["group"])} rounds</a></p>'
                f'<p><a href="../../?round={n}#history">Open this selection in Draw Ledger</a> · <a href="../">All IRCC rounds</a></p></section>' + context)
        yield f"rounds/{n}/", title, title + " CRS cut-off", (
            f'IRCC issued {row["invitations"]:,} invitations for {row["group"]}. The lowest invited CRS score was {row["score"]}.'), body
