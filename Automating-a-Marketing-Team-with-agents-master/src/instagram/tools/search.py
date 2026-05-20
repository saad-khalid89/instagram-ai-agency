import requests
import json
import os

from crewai.tools import tool
from langchain_community.document_loaders import WebBaseLoader


@tool('search internet')
def search_internet(query: str) -> str:
    """Use this tool to search the internet for information. Returns 5 results from Google search engine."""
    return _search(query)


@tool('search instagram')
def search_instagram(query: str) -> str:
    """Use this tool to search Instagram. Returns 5 results from Instagram pages."""
    return _search(f"site:instagram.com {query}", limit=5)


@tool('open page')
def open_page(url: str) -> str:
    """Use this tool to open a webpage and get its content."""
    loader = WebBaseLoader(url)
    return str(loader.load())


def _search(query, limit=5):
    url = "https://google.serper.dev/search"
    payload = json.dumps({"q": query, "num": limit})
    headers = {
        'X-API-KEY': os.getenv("SERPER_API_KEY"),
        'Content-Type': 'application/json'
    }
    response = requests.post(url, headers=headers, data=payload)
    results = response.json().get('organic', [])

    string = []
    for result in results:
        string.append(f"{result['title']}\n{result['snippet']}\n{result['link']}\n\n")

    return f"Search results for '{query}':\n\n" + "\n".join(string)
