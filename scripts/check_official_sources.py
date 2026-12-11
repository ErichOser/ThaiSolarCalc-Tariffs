#!/usr/bin/env python3
"""Monitor official PEA/MEA tariff information pages for review-triggering changes.

This deliberately detects page-content changes; it does NOT extract or publish tariff
values. Every detected change requires a human to verify the official announcement.
"""
import hashlib
import html.parser
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

SOURCES = {
    "PEA – Ft rates": "https://www.pea.co.th/our-services/tariff/ft",
    "PEA – tariff structure": "https://www.pea.co.th/our-services/tariff",
    "MEA – residential electricity calculator": "https://awspoc-www.mea.or.th/our-services/mea-service/e-service/electric-monthly-calculate",
    "MEA – historical Ft open-data set": "https://opendata.mea.or.th/dataset/ft-rate-by-type",
}
STATE_FILE = Path("monitor-state.json")
KEYWORDS = ("ค่า ft", "ค่าไฟ", "อัตรา", "บ้านอยู่อาศัย", "หน่วยละ", "บาท", "ft rate", "tariff")

class VisibleText(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag.lower() in ("script", "style", "noscript", "svg"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag.lower() in ("script", "style", "noscript", "svg") and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            value = re.sub(r"\s+", " ", data).strip()
            if value:
                self.parts.append(value)

def fingerprint(url):
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "ThaiSolarCalc-TariffMonitor/1.0 (GitHub Actions)"}
    )
    with urllib.request.urlopen(request, timeout=35) as response:
        content_type = response.headers.get("Content-Type", "")
        raw = response.read(8 * 1024 * 1024 + 1)
    if len(raw) > 8 * 1024 * 1024:
        raise RuntimeError("page exceeds 8 MB")
    decoded = raw.decode("utf-8", errors="replace")
    parser = VisibleText()
    parser.feed(decoded)
    relevant = [part for part in parser.parts
                if any(word in part.lower() for word in KEYWORDS)]
    normalized = re.sub(r"\s+", " ", " ".join(relevant)).strip().lower()
    if len(normalized) < 80:
        raise RuntimeError("page did not contain enough recognizable tariff text")
    digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
    return {"sha256": digest, "content_type": content_type}

def main():
    old = json.loads(STATE_FILE.read_text("utf-8")) if STATE_FILE.exists() else {}
    new = {}
    changes = []
    failures = []

    # Do not update the baseline unless every source was reachable.
    for name, url in SOURCES.items():
        try:
            current = fingerprint(url)
            new[name] = {"url": url, **current}
            previous = old.get(name)
            if previous and previous.get("sha256") != current["sha256"]:
                changes.append({"name": name, "url": url})
            elif not previous:
                print(f"Initial baseline recorded: {name}")
        except Exception as exc:
            failures.append(f"{name}: {exc}")

    if failures:
        print("Source checks failed; baseline was not changed:", file=sys.stderr)
        for failure in failures:
            print(f" - {failure}", file=sys.stderr)
        return 1

    STATE_FILE.write_text(
        json.dumps(new, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )

    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as handle:
            handle.write("changed<<EOF\n")
            handle.write(json.dumps(changes, ensure_ascii=False))
            handle.write("\nEOF\n")

    if changes:
        print(f"Detected {len(changes)} source change(s) requiring human review.")
    else:
        print("No changes detected in monitored source content.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
