"""Live check with no AWS call and no charge: the tools answer, the free ones with real data.

    python check.py
"""

import json
import os
import urllib.request

from specstream_strands import ALL_TOOLS, find_ready_lists, list_sample, web_search

with urllib.request.urlopen("https://api.specstream.ai/v1/search-dialects", timeout=60) as reply:
    dialects = json.load(reply)["data"]["dialects"]
print(f"API reachable: {len({d['name'] for d in dialects})} drop-in APIs on {len(dialects)} routes")
print("Tools:", ", ".join(t.tool_name for t in ALL_TOOLS))

print("\nfind_ready_lists('foundations education texas', 2):")
print(find_ready_lists(words="foundations education texas", limit=2))

print("\nlist_sample('/data/grants'), first lines:")
print("\n".join(list_sample(page="/data/grants").splitlines()[:3])[:600])

if not os.environ.get("SPECSTREAM_API_KEY"):
    print("\nweb_search without a key:", web_search(query="x"))
