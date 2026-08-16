from ddgs.exceptions import DDGSException
from ddgs import DDGS
import requests
from bs4 import BeautifulSoup

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/125.0.0.0 Safari/537.36"
)

def fetch_and_extract_text(url: str, timeout: int = 10, max_chars: int = 3000) -> dict:
    try:
        resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
        resp.raise_for_status()

        content_type = resp.headers.get("Content-Type", "")
        if "text/html" not in content_type and "application/xhtml" not in content_type:
            return {"title": "", "url": url, "extracted_text": f"[Skipped — non-HTML content: {content_type}]"}

        soup = BeautifulSoup(resp.text, "lxml")
        page_title = (soup.title.string.strip() if soup.title and soup.title.string else "")
        print(page_title)
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        container = (
            soup.find("article")
            or soup.find("main")
            or soup.body
        )

        if container is None:
            return {"title": page_title, "url": url, "extracted_text": "[No body content found]"}

        text = container.get_text(separator="\n", strip=True)
        lines = [line for line in text.splitlines() if line.strip()]
        text = "\n".join(lines)

        if len(text) > max_chars:
            text = text[:max_chars] + "\n[... truncated]"

        return text

    except requests.Timeout:
        return ""
    except requests.HTTPError as e:
        return ""
    except requests.ConnectionError:
        return ""
    except DDGSException as e:
        return ""
    except Exception as e:
        return ""

def search_web(query: str, max_results: int = 10) -> str:
    results = ""
    seen_urls = set()
    query = " "+query+ " "

    with DDGS() as ddgs:
        for r in ddgs.news(query, max_results=max_results):
            url = r["url"]
            if url not in seen_urls:
                seen_urls.add(url)
                article_text = fetch_and_extract_text(url)
                if article_text:
                    date = r.get("date", "")
                    title = r.get("title", "")
                    results += f"Title: {title}\nDate: {date}\n{article_text}\n\n"
    return results




response = (search_web("recent news about RELIANCE stock "))

# print((response.replace("\n","")))
print(len(response))
