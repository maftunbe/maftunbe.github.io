"""
Demo web scraper -> formatted Excel report.

Collects every product from https://books.toscrape.com (a public sandbox
site made for scraping practice): title, price, stock, rating, category, URL.
Output: books.xlsx with a styled data sheet + summary sheet.

Usage:
    python scraper.py              # all 50 pages (1000 items)
    python scraper.py --pages 5    # first 5 pages only
"""
import argparse
import time
from collections import defaultdict
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

BASE = "https://books.toscrape.com/"
RATING = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
HEADERS = {"User-Agent": "Mozilla/5.0 (demo-scraper)"}


def get_soup(session: requests.Session, url: str, retries: int = 3) -> BeautifulSoup:
    for attempt in range(1, retries + 1):
        try:
            r = session.get(url, headers=HEADERS, timeout=20)
            r.raise_for_status()
            r.encoding = "utf-8"
            return BeautifulSoup(r.text, "html.parser")
        except requests.RequestException as e:
            if attempt == retries:
                raise
            print(f"  retry {attempt} for {url}: {e}")
            time.sleep(2 * attempt)


def parse_detail(session, url):
    soup = get_soup(session, url)
    crumbs = soup.select("ul.breadcrumb li a")
    category = crumbs[2].get_text(strip=True) if len(crumbs) > 2 else ""
    stock_el = soup.select_one("p.instock.availability")
    stock_txt = stock_el.get_text(strip=True) if stock_el else ""
    digits = "".join(ch for ch in stock_txt if ch.isdigit())
    return category, int(digits) if digits else 0


def scrape(pages: int):
    rows = []
    with requests.Session() as s:
        url = urljoin(BASE, "catalogue/page-1.html")
        page = 1
        while url and page <= pages:
            print(f"Page {page}: {url}")
            soup = get_soup(s, url)
            for card in soup.select("article.product_pod"):
                a = card.select_one("h3 a")
                link = urljoin(url, a["href"])
                price = float(card.select_one("p.price_color").get_text(strip=True).lstrip("Â£ "))
                rating = RATING.get(card.select_one("p.star-rating")["class"][1], 0)
                category, stock = parse_detail(s, link)
                rows.append({
                    "Title": a["title"], "Category": category, "Price (GBP)": price,
                    "Rating": rating, "In stock": stock, "URL": link,
                })
                time.sleep(0.1)  # be polite to the server
            nxt = soup.select_one("li.next a")
            url = urljoin(url, nxt["href"]) if nxt else None
            page += 1
    return rows


def style_header(ws, ncols):
    fill = PatternFill("solid", fgColor="1F4E78")
    for c in range(1, ncols + 1):
        cell = ws.cell(row=1, column=c)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def save_excel(rows, path):
    if not rows:
        raise ValueError("No items scraped; Excel report was not written.")
    wb = Workbook()
    ws = wb.active
    ws.title = "Books"
    cols = list(rows[0].keys())
    ws.append(cols)
    for r in rows:
        ws.append([r[c] for c in cols])
    for i, r in enumerate(rows, start=2):
        ws.cell(row=i, column=6).hyperlink = r["URL"]
        ws.cell(row=i, column=6).style = "Hyperlink"
        ws.cell(row=i, column=3).number_format = "£#,##0.00"
    style_header(ws, len(cols))
    for i, w in enumerate([50, 20, 13, 9, 10, 60], start=1):
        ws.column_dimensions[get_column_letter(i)].width = w

    # Summary by category
    agg = defaultdict(lambda: {"n": 0, "sum": 0.0, "rating": 0, "stock": 0})
    for r in rows:
        a = agg[r["Category"]]
        a["n"] += 1; a["sum"] += r["Price (GBP)"]; a["rating"] += r["Rating"]; a["stock"] += r["In stock"]
    ss = wb.create_sheet("Summary")
    ss.append(["Category", "Items", "Avg price (GBP)", "Avg rating", "Total stock"])
    for cat, a in sorted(agg.items(), key=lambda x: -x[1]["n"]):
        ss.append([cat, a["n"], round(a["sum"] / a["n"], 2), round(a["rating"] / a["n"], 2), a["stock"]])
    style_header(ss, 5)
    for i, w in enumerate([24, 9, 16, 11, 12], start=1):
        ss.column_dimensions[get_column_letter(i)].width = w

    wb.save(path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, default=50)
    ap.add_argument("--out", default="books.xlsx")
    args = ap.parse_args()
    data = scrape(args.pages)
    save_excel(data, args.out)
    print(f"Saved {len(data)} items -> {args.out}")
