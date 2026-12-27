import os

from langchain.tools import tool
from tavily import TavilyClient


@tool
def web_search(query: str) -> dict:
    """Search the web for up-to-date information.

Use this tool for recent events, news, latest releases,
current prices, and information requiring external verification.
Returns relevant search results with source URLs.
"""
    client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

    return client.search(
        query=query,
        search_depth="basic",
        max_results=5,
        timeout=15,
    )