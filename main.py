from concurrent.futures import ThreadPoolExecutor
from collections import deque
from urllib.parse import urlparse, urljoin, urlunparse, parse_qsl, urlencode
from threading import Lock

from bs4 import BeautifulSoup
from app.scraper import get_html
from app.database import init_db, save_page


def clean_content(soup):
    # remove unwanted tags
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()

    # try main content containers first
    main = soup.find("main") or soup.find("article")

    if main:
        text = main.get_text(separator=" ", strip=True)
    else:
        # fallback: all paragraphs but filtered
        paragraphs = [p.get_text(strip=True) for p in soup.find_all("p")]
        
        # remove very short lines (noise)
        paragraphs = [p for p in paragraphs if len(p) > 40]

        text = " ".join(paragraphs)

    return text


# ---------- NORMALIZE ----------
def normalize_url(url):
    parsed = urlparse(url)
    parsed = parsed._replace(fragment="")

    query = sorted(parse_qsl(parsed.query))
    parsed = parsed._replace(query=urlencode(query))

    path = parsed.path.rstrip("/")
    parsed = parsed._replace(path=path)

    return urlunparse(parsed)


# ---------- VALID ----------
def is_valid(url, base_domain):
    parsed = urlparse(url)
    return parsed.netloc == base_domain or parsed.netloc == ""


# ---------- SHARED ----------
visited = set()
queue = deque()
lock = Lock()


# ---------- WORKER ----------
def worker(base_domain):
    while True:
        lock.acquire()
        if not queue:
            lock.release()
            return

        url = queue.popleft()
        lock.release()

        url = normalize_url(url)

        lock.acquire()
        if url in visited:
            lock.release()
            continue
        visited.add(url)
        lock.release()

        print("Crawling:", url)

        html = get_html(url)
        if not html:
            continue

        soup = BeautifulSoup(html, "html.parser")

        # -------- DATA EXTRACTION --------
        title = soup.title.string.strip() if soup.title and soup.title.string else "No Title"

        meta_tag = soup.find("meta", attrs={"name": "description"})
        meta = meta_tag["content"].strip() if meta_tag and meta_tag.get("content") else ""

        headings_list = []
        for tag in ["h1", "h2", "h3"]:
            for h in soup.find_all(tag):
                text = h.get_text(strip=True)
            if len(text) > 3:   # filter garbage
                headings_list.append(text)

        headings = " | ".join(headings_list)

        content = clean_content(soup)

        save_page(url, title, meta, headings, content)

        # -------- LINK EXTRACTION --------
        for link in soup.find_all("a", href=True):
            full_url = normalize_url(urljoin(url, link["href"]))

            if is_valid(full_url, base_domain):
                lock.acquire()
                if full_url not in visited:
                    queue.append(full_url)
                lock.release()


# ---------- MAIN ----------
def main():
    init_db()

    start_url = "https://quotes.toscrape.com"
    base_domain = urlparse(start_url).netloc

    queue.append(start_url)

    # threads count (adjust)
    NUM_THREADS = 5

    with ThreadPoolExecutor(max_workers=NUM_THREADS) as executor:
        for _ in range(NUM_THREADS):
            executor.submit(worker, base_domain)

    print(f"\nDone. Pages crawled: {len(visited)}")


if __name__ == "__main__":
    main()
    
    
