"""Offline tests: no browser or network needed."""
import sys
import zipfile
from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).parent.parent))
from playwrightScraper import columns, extract_headlines, save_to_excel

HTML = """
<a href="https://ca.finance.yahoo.com/news/one-123.html"><h3>Link around heading</h3></a>
<h3><a href="/video/two-456.html">Link inside heading</a></h3>
<a href="https://ca.finance.yahoo.com/news/one-123.html"><h3>Duplicate</h3></a>
<a href="/quote/NVDA/news/"><h2>Recent News</h2></a>
<a href="https://ca.finance.yahoo.com/"><h2>Home</h2></a>
<a><h3>No href</h3></a>
<h3>No link</h3>
"""


def test_extract_headlines_keeps_only_unique_articles():
    rows = extract_headlines(BeautifulSoup(HTML, "html.parser"))
    assert [(r["NEWS"], r["LINK"]) for r in rows] == [
        ("Link around heading", "https://ca.finance.yahoo.com/news/one-123.html"),
        ("Link inside heading", "https://ca.finance.yahoo.com/video/two-456.html"),
    ]


def test_save_to_excel_handles_empty_sheets_and_formula_text(tmp_path):
    out = tmp_path / "out.xlsx"
    row = {"NEWS": '=1+1 "quoted"', "LINK": "https://example.com/" + "a" * 300, "Keyword": "tbd"}
    save_to_excel({
        "BTC-USD": pd.DataFrame([row], columns=columns),
        "^GSPC": pd.DataFrame([], columns=columns),
    }, out)
    with zipfile.ZipFile(out) as z:
        sheet = z.read("xl/worksheets/sheet1.xml").decode()
        tables = [n for n in z.namelist() if n.startswith("xl/tables/")]
    assert "<f>" not in sheet  # the headline stays text
    assert "<hyperlink " in sheet
    assert len(tables) == 2
