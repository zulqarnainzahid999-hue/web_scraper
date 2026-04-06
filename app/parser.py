from bs4 import BeautifulSoup

def parse_quotes(html):
    soup = BeautifulSoup(html, "html.parser")

    quotes = soup.find_all("span", class_="text")
    authors = soup.find_all("small", class_="author")

    data = []
    for q, a in zip(quotes, authors):
        data.append({
            "quote": q.text,
            "author": a.text
        })

    # next page link
    next_btn = soup.find("li", class_="next")
    next_url = None
    if next_btn:
        next_url = next_btn.find("a")["href"]

    return data, next_url