#!/usr/bin/env python3
import os
import time
import random
import argparse
import re
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import requests

# ========= CONFIG ==========
# chỉnh đường dẫn msedgedriver.exe của bạn ở đây:
DRIVER_PATH = r"E:\Workspace\project\clone\Brainiac\edgedriver_win64\msedgedriver.exe"
# ===========================

# headers cơ bản cho requests (khi dùng để tải PDF)
REQ_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/115.0.0.0 Safari/537.36",
    "Referer": ""
}

def sanitize_filename(filename):
    return re.sub(r'[^\w\.-]', '_', filename)

def get_driver(headless=False):
    options = webdriver.EdgeOptions()
    if headless:
        options.add_argument("--headless=new")
    # thêm một số option thường hữu ích
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-blink-features=AutomationControlled")
    # set user agent explicitly
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
    )
    # window size giúp site render desktop layout
    options.add_argument("window-size=1400,900")

    service = Service(DRIVER_PATH)
    driver = webdriver.Edge(service=service, options=options)
    return driver

def selenium_cookies_to_requests(driver):
    """Chuyển cookie từ selenium sang dict dùng cho requests"""
    cookies = driver.get_cookies()
    return {c['name']: c['value'] for c in cookies}

def accept_cookies_if_any(driver):
    """Cố click accept cookie nếu có (nhiều site dùng button text như Accept/Agree)"""
    try:
        # thử một số selector/thẻ phổ biến
        selectors = [
            "button#onetrust-accept-btn-handler",
            "button[aria-label*='Accept']",
            "button:contains('Accept')",
            "button:contains('Agree')",
            "button[title*='Accept']",
            "button[class*='cookie']",
        ]
        # thử các XPaths text-based
        xpaths = [
            "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'), 'accept')]",
            "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'), 'agree')]",
            "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'), 'got it')]",
        ]
        # try selectors via JS querySelectorAll
        for sel in ["button[aria-label='accept']", "button[aria-label='Accept']", "button[id*='accept']"]:
            try:
                el = driver.find_element(By.CSS_SELECTOR, sel)
                el.click()
                time.sleep(0.5)
                return True
            except Exception:
                pass
        # try xpath text matches
        for xp in xpaths:
            try:
                el = driver.find_element(By.XPATH, xp)
                el.click()
                time.sleep(0.5)
                return True
            except Exception:
                pass
    except Exception:
        pass
    return False

def get_abstract_urls(driver, jel_code, max_pages=5, wait_timeout=30, debug_dir=None):
    base_url = "https://papers.ssrn.com/sol3/JELJOUR_Results.cfm"
    abstract_urls = []

    for page in range(1, max_pages + 1):
        url = f"{base_url}?form_name=Jel&code={jel_code}&npage={page}&lim=false"
        print(f"🌍 Fetching {url}")
        driver.get(url)

        # thử accept cookie / close overlays
        accept_cookies_if_any(driver)

        try:
            WebDriverWait(driver, wait_timeout).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "a.title"))
            )
        except Exception as e:
            print(f"⚠ No abstracts found on page {page} (waited {wait_timeout}s). Exception: {e}")
            # lưu debug info
            if debug_dir:
                os.makedirs(debug_dir, exist_ok=True)
                screenshot = os.path.join(debug_dir, f"page_{page}.png")
                htmlfile = os.path.join(debug_dir, f"page_{page}.html")
                try:
                    driver.save_screenshot(screenshot)
                    with open(htmlfile, "w", encoding="utf-8") as f:
                        f.write(driver.page_source)
                    print(f"  -> Saved debug screenshot & html: {screenshot}, {htmlfile}")
                except Exception as _:
                    pass
            continue

        # nếu element xuất hiện, parse
        soup = BeautifulSoup(driver.page_source, "html.parser")
        links = soup.select("a.title")
        found = 0
        for link in links:
            href = link.get("href")
            if href and "abstract_id=" in href:
                full_url = "https://papers.ssrn.com/sol3/" + href if not href.startswith("http") else href
                abstract_urls.append(full_url)
                found += 1
        print(f"✅ Page {page}: Found {found} abstracts")
        # nghỉ nhẹ
        time.sleep(random.uniform(1.0, 2.0))
    return abstract_urls

def download_pdf_with_requests(driver, abstract_url, output_dir, req_headers=None, retries=2):
    """Mở abstract bằng selenium (để tránh 403), sau đó lấy link PDF và dùng requests tải"""
    print(f"🔎 Visiting abstract (selenium): {abstract_url}")
    driver.get(abstract_url)
    time.sleep(random.uniform(2.0, 3.5))
    # optionally accept cookie again
    accept_cookies_if_any(driver)

    soup = BeautifulSoup(driver.page_source, "html.parser")
    title_tag = soup.select_one("h1")
    title = title_tag.get_text(strip=True) if title_tag else "unknown_title"
    filename = sanitize_filename(title) + ".pdf"

    pdf_link_tag = soup.select_one("a[data-abstract-id], a[href*='Delivery.cfm'], a[href*='/Delivery']")

    if not pdf_link_tag:
        # nhiều SSRN có link tải dạng <a id="download" href="...">
        pdf_link_tag = soup.select_one("a#download, a[href*='download']")
    if not pdf_link_tag:
        print(f"⚠ No PDF link found at {abstract_url}")
        # debug save html
        return False

    pdf_href = pdf_link_tag.get("href")
    if not pdf_href:
        print("⚠ PDF link element has no href")
        return False

    pdf_url = pdf_href if pdf_href.startswith("http") else "https://papers.ssrn.com/sol3/" + pdf_href

    # build requests session with cookies from selenium
    s = requests.Session()
    cookies = selenium_cookies_to_requests(driver)
    for k, v in cookies.items():
        s.cookies.set(k, v)
    # set headers incl Referer
    headers = req_headers.copy() if req_headers else {}
    headers["Referer"] = abstract_url

    # try download
    for attempt in range(1, retries + 1):
        try:
            r = s.get(pdf_url, headers=headers, timeout=30)
            if r.status_code == 200 and r.headers.get("content-type", "").lower().startswith("application/pdf"):
                path = os.path.join(output_dir, filename)
                with open(path, "wb") as f:
                    f.write(r.content)
                print(f"📥 Downloaded: {path}")
                return True
            else:
                print(f"  attempt {attempt}: got status {r.status_code}, content-type={r.headers.get('content-type')}")
        except Exception as e:
            print(f"  attempt {attempt} exception: {e}")
        time.sleep(2 + random.random()*2)
    print(f"❌ Failed to download PDF after {retries} attempts: {pdf_url}")
    return False

def main():
    parser = argparse.ArgumentParser(description="SSRN Scraper (Selenium robust)")
    parser.add_argument("--jel_code", required=True, help="JEL code (e.g., G00)")
    parser.add_argument("--max_pages", type=int, default=2, help="Max pages to scrape")
    parser.add_argument("--output_dir", default="./pdfs", help="Folder to save PDFs")
    parser.add_argument("--headless", type=lambda s: s.lower() in ("1","true","yes"), default=False,
                        help="Run headless: true/false (default false)")
    parser.add_argument("--debug_dir", default="./debug_pages", help="Save screenshots/html when page fails")
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    os.makedirs(args.debug_dir, exist_ok=True)

    print(f"🔍 Scraping SSRN for JEL code {args.jel_code} (max_pages={args.max_pages}) headless={args.headless}")
    driver = get_driver(headless=args.headless)
    try:
        abstracts = get_abstract_urls(driver, args.jel_code, args.max_pages, wait_timeout=30, debug_dir=args.debug_dir)
        print(f"🔗 Total abstracts: {len(abstracts)}")
        for url in abstracts:
            success = download_pdf_with_requests(driver, url, args.output_dir, req_headers=REQ_HEADERS, retries=3)
            # small pause
            time.sleep(random.uniform(1.5, 3.0))
    finally:
        try:
            driver.quit()
        except Exception:
            pass

if __name__ == "__main__":
    main()
