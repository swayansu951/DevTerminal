from ddgs import DDGS
from typing import Any
from langchain.tools import tool

@tool
def text_websearch(query:str) -> dict[str,Any]:
    """A small websearch for small and minimal use of web based on only text content search.
        Args:
            query : query to search."""
    searcher = DDGS()

    results = searcher.text(query, max_results=3)

    return [{
        "title" : result["title"],
        "URL" : result["href"],
        "body" : result["body"],
    } for result in results]

@tool
def news_websearch(query:str) -> dict[str,Any]:
    """A small websearch for small and minimal use of web based on only news content search.
        Args:
            query : query to search."""
    searcher = DDGS()

    results = searcher.news(query, timelimit="w", max_results=5)

    return [{
        "title" : result["title"],
        "URL" : result["url"],
        "body" : result["body"],
        "source" : result["source"],
    } for result in results]

@tool
def image_websearch(query:str) -> dict[str,Any]:
    """A small websearch for small and minimal use of web based on only image related content search."""
    searcher = DDGS()

    results = searcher.images(query, max_results=3)

    return [{
        "title" : result["title"],
        "image" : result["image"],
        "URL" : result["url"],
        "body" : result["body"],
        "source" : result["source"],
    } for result in results]

@tool
def video_websearch(query:str) -> dict[str,Any]:
    """A small websearch for small and minimal use of web based on only video related content search."""

    searcher = DDGS()

    results = searcher.videos(query, max_results=3)

    return [{
        "title" :  result["title"],
        "URL" : result["embed_url"],
        "description" : result["description"],
        "publisher" : result["publisher"],
        "images" : result["images"],
        "duration" : result["duration"],
    } for result in results]
