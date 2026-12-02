"""Strands Agents tools backed by SpecStream, the live web data engine. Standard library HTTP, no SDK.

    web_search        GET  /v1/web-search on the fast tier, $1 per 1,000 searches       key
    read_page         POST /v1/extract, main text as Markdown, $0.80 per 1,000 pages     key
    find_ready_lists  GET  /v1/data/lists/search, lists by words with row counts         no key, free
    list_sample       GET  /v1/data/lists/sample, the 10 newest rows of a list           no key, free

The key comes from SPECSTREAM_API_KEY (Agents & API at https://specstream.ai/workspace). A failed call returns its
reason as text, so the model can read it and choose its next step.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request

from strands import tool

API = "https://api.specstream.ai"
USER_AGENT = "aws-bedrock-strands-specstream/1.0"


def _call(path: str, params: dict | None = None, body: dict | None = None, keyed: bool = False) -> dict:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if keyed:
        key = os.environ.get("SPECSTREAM_API_KEY", "")
        if not key:
            raise RuntimeError("SPECSTREAM_API_KEY is not set (Agents & API at https://specstream.ai/workspace)")
        headers["Authorization"] = f"Bearer {key}"
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    query = urllib.parse.urlencode({k: v for k, v in (params or {}).items() if v not in (None, "")})
    request = urllib.request.Request(f"{API}{path}{'?' + query if query else ''}", data=data, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=90) as reply:
            return json.load(reply)
    except urllib.error.HTTPError as error:
        text = error.read().decode("utf-8", "replace")
        try:
            detail = json.loads(text).get("error")
            text = detail.get("message") if isinstance(detail, dict) else (detail or text)
        except (ValueError, AttributeError):
            pass
        raise RuntimeError(f"HTTP {error.code}: {str(text)[:300]}") from None


@tool
def web_search(query: str, count: int = 8) -> str:
    """Search the live web and return ranked results with title, URL and snippet.

    Use this for anything current, recent or outside your training data, and cite the URLs you use.

    Args:
        query: What to search for, in plain words.
        count: How many results to return, 1 to 20.
    """
    try:
        reply = _call("/v1/web-search", {"q": query, "num": max(1, min(int(count), 20)), "speed": "fast"}, keyed=True)
    except RuntimeError as error:
        return f"Search failed: {error}"
    sources = (reply.get("data") or {}).get("sources") or []
    if not sources:
        return "No results."
    return "\n\n".join(
        f"{i}. {s.get('title') or ''}\n{s.get('url') or ''}\n{s.get('snippet') or ''}" for i, s in enumerate(sources, 1)
    )


@tool
def read_page(url: str, max_chars: int = 12000) -> str:
    """Read one web page, PDF or Office file and return its main text as Markdown.

    Args:
        url: The full https address of the page.
        max_chars: The most characters of text to return.
    """
    try:
        reply = _call("/v1/extract", body={"urls": [url], "format": "markdown"}, keyed=True)
    except RuntimeError as error:
        return f"Reading failed: {error}"
    results = (reply.get("data") or {}).get("results") or []
    if not results:
        return "The page could not be read."
    page = results[0]
    return f"# {page.get('title') or ''}\n{page.get('url') or url}\n\n{(page.get('text') or '')[:max_chars]}"


@tool
def find_ready_lists(words: str, limit: int = 10) -> str:
    """Find SpecStream's ready data lists (companies, nonprofits, grants, permits, carriers and more) by words.

    Returns each list's path, title, row count and price. Free, no key needed.

    Args:
        words: What the list holds, such as "foundations funding education in texas".
        limit: How many lists to return, 1 to 100.
    """
    try:
        lists = _call("/v1/data/lists/search", {"q": words, "limit": max(1, min(int(limit), 100))}).get("lists") or []
    except RuntimeError as error:
        return f"List search failed: {error}"
    if not lists:
        return "No list matches."
    return "\n".join(
        f"{item.get('page')}  {item.get('rows') or 0:,} rows  ${item.get('price_usd') or 0:,.2f}  {item.get('title') or ''}"
        for item in lists
    )


@tool
def list_sample(page: str) -> str:
    """Return the 10 newest rows of one ready data list as JSON lines, with each row's official source. Free, no key.

    Args:
        page: The list's path, such as /data/grants, as find_ready_lists returns it.
    """
    try:
        reply = _call("/v1/data/lists/sample", {"page": page})
    except RuntimeError as error:
        return f"Sample failed: {error}"
    columns = reply.get("columns") or []
    rows = []
    for row in reply.get("rows") or []:
        row = dict(zip(columns, row)) if isinstance(row, list) else row
        rows.append(json.dumps({k: v for k, v in row.items() if not k.startswith("_")}, ensure_ascii=False))
    total = reply.get("total_rows") or 0
    return f"{reply.get('title') or page}: {total:,} rows in all, the 10 newest:\n" + "\n".join(rows)
