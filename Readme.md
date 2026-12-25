# Yahoo Finance News Scraper

Collects the latest headlines from [Yahoo Finance Canada](https://ca.finance.yahoo.com/), searches for each stock you follow, and saves everything to an Excel workbook with one sheet per ticker.

![The scraper searching Yahoo Finance for four tickers and saving the headlines to Excel](docs/demo.gif)

## Setup

You need Python 3.11 or newer.

```bash
git clone https://github.com/AaleenSyed/WebScraping.git
cd WebScraping
python -m venv venv
source venv/Scripts/activate    # Git Bash; on macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

In PowerShell, activate with `venv\Scripts\Activate.ps1` instead.

## Usage

```bash
python playwrightScraper.py                      # PLTR, NVDA, SOUN and BTC-USD
python playwrightScraper.py AAPL MSFT "^GSPC"    # your own tickers
python playwrightScraper.py AAPL -o apple.xlsx   # choose the output file
python playwrightScraper.py --headed --slow-mo 500   # watch the browser work
```

The default output, `yahoo_headlines.xlsx`, is overwritten on each run. Each sheet is a formatted table:

| Column | Contents |
| --- | --- |
| `NEWS` | Headline |
| `LINK` | Clickable link to the article or video |
| `Keyword` | Placeholder (`tbd`), not filled in yet |

If a ticker can't be found, the others are still saved. The script then lists the ones that failed and exits with an error code.

### Without a browser

`simpleScraper.py` prints the front-page headlines using only `requests` and BeautifulSoup. It is faster, but it can't search for tickers.

```bash
python simpleScraper.py
```

## How it works

1. Playwright opens Yahoo Finance in Chromium and declines optional cookies.
2. It types each ticker into the search box and waits for that stock's page. If the search doesn't respond, it retries, then opens the quote page directly.
3. BeautifulSoup finds the headings that link to an article or video, and removes duplicates.
4. pandas and XlsxWriter write the workbook.

## Tests

The tests run offline:

```bash
pip install pytest
pytest
```

## Troubleshooting

- **`Executable doesn't exist`**: run `playwright install chromium`.
- **`Permission denied` when saving**: close the workbook in Excel and run the script again.
- **Every ticker fails**: Yahoo may have changed its page. Run with `--headed` to see what happens.

This is a personal learning project and is not affiliated with Yahoo. Check Yahoo's terms of service before using it, and keep the request rate low.
