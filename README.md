# Strands Agents tools for Amazon Bedrock: live web search, Markdown page reading and ready data lists

Four [Strands Agents](https://strandsagents.com) tools that give an agent on Amazon Bedrock the live web through [SpecStream](https://specstream.ai/search-api?src=gh-strands), the live web data engine: ranked search results, the main text of any page, PDF or Office file as Markdown, and SpecStream's ready lists of companies, nonprofits, foundations, grants and other records with each row's official source. Plain `@tool` functions, standard library HTTP, no extra SDK.

| Tool | Route on `https://api.specstream.ai` | Price |
|---|---|---|
| `web_search` | `GET /v1/web-search`, fast tier | $1 per 1,000 searches |
| `read_page` | `POST /v1/extract`, Markdown | $0.80 per 1,000 pages |
| `find_ready_lists` | `GET /v1/data/lists/search` | free, no key |
| `list_sample` | `GET /v1/data/lists/sample`, the 10 newest rows | free, no key |

The fast tier answers in 937 ms median over 6,548 live calls in the 7 days to December 1, 2026. SpecStream is first on WideSearch and scores 99 on SimpleQA Verified.

## Run

```bash
git clone https://github.com/specstream/aws-bedrock-strands-specstream
cd aws-bedrock-strands-specstream
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt          # strands-agents
python check.py                          # live, no key, no AWS call, nothing charged
```

```
API reachable: 70 drop-in APIs on 78 routes
Tools: web_search, read_page, find_ready_lists, list_sample

find_ready_lists('foundations education texas', 2):
/data/funders/cause/education/texas  2,127 rows  $101.27  Private foundations funding education in Texas
/data/funders/cause/education/texas/grants-over-100-thousand  1,648 rows  $82.40  Private foundations that paid $100,000 or more in grants ...
```

Then the agent, with AWS credentials that can call a Bedrock model and a SpecStream key from Agents & API at [specstream.ai/workspace](https://specstream.ai/workspace). A new account gets $2 of credit with no card, which is 2,000 fast searches.

```bash
export SPECSTREAM_API_KEY=your_key
python agent.py "Which foundations fund STEM education in Texas, and what did the largest pay last year?"
```

## In your agent

```python
from strands import Agent
from specstream_strands import ALL_TOOLS, web_search, read_page

agent = Agent(tools=ALL_TOOLS)               # Strands' default model on Amazon Bedrock
agent("What did AWS announce for Bedrock this week? Cite the pages.")

# or only the web tools, on a model you choose
from strands.models import BedrockModel
agent = Agent(model=BedrockModel(model_id="<a model your account can call>", region_name="us-east-1"),
              tools=[web_search, read_page])
```

Each tool returns text the model reads directly. A failed call returns its reason, such as `HTTP 401` for a wrong key, instead of raising, so the agent can say what went wrong. The key is read from `SPECSTREAM_API_KEY`; on AWS, put it in Secrets Manager and set the variable at start.

## Moving from Bing grounding or Google CSE

SpecStream also answers the Bing Web Search v7 and Google Custom Search JSON API requests in their own shapes, so a Lambda or tool that calls either keeps its parsing code:

```diff
- https://api.bing.microsoft.com/v7.0/search
+ https://api.specstream.ai/v7.0/search
- https://www.googleapis.com/customsearch/v1?key=GOOGLE_KEY&cx=CX&q=...
+ https://api.specstream.ai/customsearch/v1?key=SPECSTREAM_KEY&q=...
```

Microsoft retired the Bing Search APIs in August 2025, and Google ends the Custom Search JSON API on January 1, 2027. SpecStream answers 70 APIs in all.

## Prices

| | Price |
|---|---|
| Free credit on sign-up | $2, which is 2,000 fast searches, no card |
| Fast search, every drop-in route | $1 per 1,000 |
| Extract API, page text as Markdown | $0.80 per 1,000 pages |
| Ready list rows by API | 5¢ a row the first time, free after |
| [Monthly Pro Pass](https://specstream.ai/v1/billing/credit-plans/checkout?plan=starter) | $49 a month: 5,000 ready list rows a month and $49 of API credit |

## Links

* Search API: [specstream.ai/search-api](https://specstream.ai/search-api)
* Extract API: [specstream.ai/extract-api](https://specstream.ai/extract-api)
* Ready data lists: [specstream.ai/data](https://specstream.ai/data)
* Every drop-in API: [specstream.ai/migrate](https://specstream.ai/migrate)
* Prices: [specstream.ai/pricing](https://specstream.ai/pricing)

## Related data and plans

* Side by side: [SerpApi alternative](https://specstream.ai/alternatives/serpapi), [Exa alternative](https://specstream.ai/alternatives/exa), [Tavily alternative](https://specstream.ai/alternatives/tavily), [Firecrawl alternative](https://specstream.ai/alternatives/firecrawl)
* Open samples with DOIs: [SpecStream tools](https://zenodo.org/records/23904369) and [Open Web Authority 100K](https://zenodo.org/records/24798026)
* API reference, quickstarts and the MCP server: [specstream.ai/docs](https://specstream.ai/docs)
* Every request ready to run in Postman: [SpecStream API collection](https://www.postman.com/specstream-9463290/specstream/collection/b1o0cmn/specstream-api)
* Ready datasets searched in plain words: [dataset finder](https://specstream.ai/tools/dataset-finder)
* Current offers: [specstream.ai/deals](https://specstream.ai/deals)
* Monthly plans: Starter $49, Growth $199 and Scale $499, each fee paid back as API credit; Enterprise from $2,500 a month. Every new account starts with $2 of credit, no card: [specstream.ai/pricing](https://specstream.ai/pricing)

## License

MIT
