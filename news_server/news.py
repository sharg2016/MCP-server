import feedparser
import httpx
from mcp.server import MCPServer

mcp = MCPServer("news_server")

TOP_NEWS_URL = "https://news.google.com/rss"
SEARCH_NEWS_URL = "https://news.google.com/rss/search"
DEFAULT_PARAMS = {"hl": "en-IN", "gl": "IN", "ceid": "IN:en"}


async def fetch_news(url: str, params: dict, limit: int) -> str:
    try:
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()

    except httpx.HTTPError as e:
        return f"failed to fetch news: {e}"

    feed = feedparser.parse(response.text)
    entries = feed.entries[:limit]
    if not entries:
        return "no news article found."

    lines = []
    for i, entry in enumerate(entries, start=1):
        title = entry.get("title", "No title")
        link = entry.get("link", "")
        published = entry.get("published", "unknown date")
        lines.append(f"{i}. {title}\n Published: {published}\n Link: {link}")

    return "\n\n".join(lines)


@mcp.tool()
async def get_top_news(limit: int = 5) -> str:
    """
    Get top five google news for the day
    Agrs:
    limit : get limit number of news from google , ranges 1 to 10 and default value is 5.

    """

    if not 1 <= limit <= 10:
        return f"limit is not in range 1 - 10 {limit}"

    top_news = await fetch_news(TOP_NEWS_URL, DEFAULT_PARAMS, limit)

    if not top_news:
        return "could not fetch top news."

    return top_news


@mcp.tool()
async def search_news(topic: str, limit: int = 5) -> str:
    """
    Search google news according to topics.

    Args:
    topic: topic of the news
    limit : get limit number of news between 1 to 10, default value is 5.
    """

    if not 1 <= limit <= 10:
        return "please enter the limit between 1 to 10."

    if not topic.strip():
        return "there is no topic to search"

    params = {"q": topic, **DEFAULT_PARAMS}

    news = await fetch_news(SEARCH_NEWS_URL, params, limit)

    return news


if __name__ == "__main__":
    mcp.run()
