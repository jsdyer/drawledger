"""Collect the IRCC round history and validate it before replacing the saved edition."""
from datetime import date, datetime, timezone
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit

DATA = Path(__file__).resolve().parents[1] / "web/data"
FEED = "https://www.canada.ca/content/dam/ircc/documents/json/ee_rounds_123_en.json"


class InstructionLink(HTMLParser):
    href = None

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href")


def parse(rows, previous=()):
    result = {}
    for row in rows:
        number = row["drawNumber"].strip()
        if not re.fullmatch(r"[1-9]\d*[a-z]?", number) or number in result:
            raise ValueError(f"Invalid or duplicated round number: {number}")
        link = InstructionLink()
        link.feed(row["drawNumberURL"])
        path = (link.href or "").removeprefix("/content/canadasite")
        if not path.startswith("/en/immigration-refugees-citizenship/") or urlsplit(path).netloc:
            raise ValueError(f"Unexpected instruction link for {number}")
        score = int(row["drawCRS"])
        invitations = int(row["drawSize"].replace(",", ""))
        name = row["drawName"].strip()
        if not name or not 0 <= score <= 1200 or invitations <= 0:
            raise ValueError(f"Incomplete source record for {number}")
        result[number] = dict(number=number, date=date.fromisoformat(row["drawDate"]).isoformat(),
                              group=name, score=score, invitations=invitations,
                              tie=row["drawCutOff"].strip(), source="https://www.canada.ca" + path)
    if not result or set(previous) - result.keys():
        raise ValueError("The source is empty or lost previously published round numbers")
    return sorted(result.values(), key=lambda r: (r["date"], int(re.match(r'\d+', r['number'])[0]), r["number"]), reverse=True)


def save(name, payload):
    path = DATA / name
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    temp.replace(path)


def main():
    # The public CDN can intermittently stall before sending headers to hosted runners.
    response = subprocess.run([
        "curl", "--fail", "--silent", "--show-error", "--location", "--compressed",
        "--connect-timeout", "15", "--max-time", "50", "--retry", "3", "--retry-delay", "3",
        "--user-agent", "CoolCode-DrawLedger/1.0 (+https://coolcode.ca/drawledger/)",
        "--header", "Accept: application/json", FEED,
    ], check=True, stdout=subprocess.PIPE)
    raw = json.loads(response.stdout)
    old = DATA / "rounds.json"
    previous = [r["number"] for r in json.loads(old.read_text())] if old.exists() else []
    rounds = parse(raw["rounds"], previous)
    checked = datetime.now(timezone.utc).date().isoformat()
    save("rounds.json", rounds)
    save("edition.json", dict(retrieved=checked, count=len(rounds), start=rounds[-1]["date"], end=rounds[0]["date"]))
    print(f"Checked {len(rounds)} IRCC rounds through {rounds[0]['date']}")


if __name__ == "__main__":
    main()
