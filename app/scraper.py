import requests
import random
import time

def get_html(url):
    headers_list = [
        {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
        {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"},
        {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}
    ]

    headers = random.choice(headers_list)

    try:
        time.sleep(random.uniform(1, 3))  # delay (VERY important)

        res = requests.get(url, headers=headers, timeout=10)
        res.raise_for_status()
        return res.text

    except requests.exceptions.RequestException as e:
        print("Request Error:", e)
        return None