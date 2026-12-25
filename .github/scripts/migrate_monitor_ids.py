#!/usr/bin/env python3
"""Backfill monitor categories without changing RSS item GUIDs or content."""
from pathlib import Path
import re
from xml.sax.saxutils import escape

IDS = {
    "feeds/striimauskulttuuri/news-report.xml": "striimauskulttuuri_news-report_striimaajat-ja-aiheet",
    "feeds/euroviisut/news-report.xml": "euroviisut_news-report",
    "feeds/tokusatsu/review.xml": "tokusatsu_review",
    "feeds/taylor-swift/news-report.xml": "taylor-swift_news-report",
    "feeds/gurmeet-ram-rahim/news-report.xml": "gurmeet-ram-rahim_news-report",
    "feeds/avaruus/news-report.xml": "avaruus_news-report",
    "feeds/tolkien/news-report.xml": "tolkien_news-report",
    "feeds/ohjelmoitava-elektroniikka/practical-guide.xml": "ohjelmoitava-elektroniikka_practical-guide",
    "feeds/muumit/news-report.xml": "muumit_news-report",
    "feeds/intialaiset-elokuvat/news-report.xml": "intialaiset-elokuvat_news-report_intialaiset-elokuvantekijat",
    "feeds/intialaiset-elokuvat/screening-monitor.xml": "intialaiset-elokuvat_screening-monitor",
    "feeds/wakaliwood/news-report.xml": "wakaliwood_news-report",
    "feeds/muumit/event-monitor.xml": "muumit_event-monitor",
    "feeds/shakkidraamat/news-report.xml": "shakkidraamat_news-report",
    "feeds/uutiset/news-report.xml": "uutiset_news-report",
    "feeds/tokusatsu/news-report.xml": "tokusatsu_news-report"
}
for filename, monitor in IDS.items():
    path = Path(filename)
    if not path.is_file():
        continue
    text = path.read_text(encoding="utf-8")
    category = '<category domain="monitor">' + escape(monitor) + '</category>'
    def update(match):
        item = match.group(0)
        pattern = r'<category\s+domain=["\x27]monitor["\x27][^>]*>[^<]*</category>'
        if re.search(pattern, item):
            return re.sub(pattern, lambda _: category, item)
        return item.replace("<item>", "<item>" + category, 1)
    result = re.sub(r"<item(?:\s[^>]*)?>.*?</item>", update, text, flags=re.S)
    if result != text:
        path.write_text(result, encoding="utf-8")
