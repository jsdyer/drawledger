# Draw Ledger

[Explore the published Express Entry rounds](https://coolcode.ca/drawledger/).

<!-- coolcode:guide -->
Start with the latest invitation explained in plain language, the largest draw or the first published round. Filter by an exact IRCC category to compare scores and invitation counts. Select a bar to filter by year. The annual bars total invitations for the selected round type across all years in the archive. The newest year can be incomplete. Entering an exact round number hides the annual chart. Paired bars show up to eight recent matches, and the summary covers all matching rounds. Open any draw for its tie-break and ministerial instructions. Search a round number such as 91a to find decisions made on the same date.
Open **Replay a CRS score** and try 410 against four French-language 2026 Version 2 rounds. Change it to 407 to see the tie-break for round 452. The score stays in the tab. A threshold alone cannot establish eligibility, pool membership or an invitation.
<!-- /coolcode:guide -->

## Replay a historical score

[Replay a CRS score](https://coolcode.ca/drawledger/#replay) compares a hypothetical whole number with cut-offs for one exact IRCC label. The initial example covers French-language 2026 Version 2 rounds 450, 452, 455 and 460. At 410, two cut-offs are lower and two are higher. At 407, round 452 ties and the record identifies the published profile submission tie-break. The bar length represents the absolute point difference scaled to the largest gap in the selection. The score stays in memory, outside URLs and local storage. Archive filters below the replay remain separate. Eligibility, pool membership and invitation outcomes require more than a score.

The app reads a saved copy of [IRCC’s English Express Entry round feed](https://www.canada.ca/content/dam/ircc/documents/json/ee_rounds_123_en.json). The score is the CRS of the lowest-ranked candidate invited in that round. Counts are invitations. Early decisions may omit the tie-break. Source categories and their versions remain separate. No eligibility, forecast or profile calculation is performed. Filter values stay in the browser and are linkable in the URL. Source content is attributed to Immigration, Refugees and Citizenship Canada under [Canada.ca terms](https://www.canada.ca/en/transparency/terms.html).

## Expand or customize

The replay derives its choices from the archive. To change the dated example, edit `sample` in `web/replay-model.mjs`, the example button in `scripts/explorer.py` and the replay tests. The collector takes all rounds, labels and years directly from the feed. Edit the parser in `scripts/refresh.py` if IRCC changes its fields. Round numbers can have letter suffixes. A duplicate number, missing previously saved round or malformed record fails the collection. The retrieval date is recorded only after validating new source data.

`refresh.yml` checks the feed daily at 16:37 UTC or on manual/watchdog dispatch with no inputs. The workflow tests, builds, commits a changed edition as the Actions bot, and dispatches `pages.yml` to deploy it. An independent weekly schedule guard can re-enable the collector after repository inactivity. A usual code push tests and publishes the saved edition. Open the last successful deployment when a source check fails.

Run `python3 scripts/refresh.py` to collect, `node --test tests/*.test.mjs` and `python3 -m unittest discover -s tests` to check, and `python3 scripts/build.py` to create the static site. The build creates crawlable per-round and category histories in `rounds/` and writes their child sitemap. Browser checks use Playwright from `tests/browser-requirements.txt` and Chromium.
