# Web Scraper → Excel Report (demo)

Collects **1,000 products** from a public e-commerce sandbox (books.toscrape.com) and delivers a ready-to-use Excel report.

**What it does**
- Crawls all 50 catalogue pages + every product page
- Extracts title, category, price, rating, stock quantity, link
- Retries on network errors, polite request delay
- Exports a styled `.xlsx`: frozen header, filters, clickable links, currency format
- Second sheet **Summary**: items, average price, average rating and total stock per category

**Run**
```
pip install requests beautifulsoup4 openpyxl
python scraper.py            # full run (~1000 items)
python scraper.py --pages 5  # quick test
```

**Can be adapted to:** marketplaces, competitor price monitoring, real-estate listings, job boards, business directories — with daily scheduling and delivery to Google Sheets, email or Telegram.
