"""A Strands agent on Amazon Bedrock with live web search, page reading and SpecStream's ready data lists.

    export SPECSTREAM_API_KEY=your_key      # Agents & API at https://specstream.ai/workspace
    # AWS credentials with Bedrock model access, as for any Strands agent
    python agent.py "Which foundations fund STEM education in Texas, and what did the largest pay last year?"
"""

import sys

from strands import Agent

from specstream_strands import ALL_TOOLS

SYSTEM = (
    "You answer with facts from the live web and SpecStream's ready data lists. "
    "Search, then read the pages you rely on, and cite each fact's URL. "
    "For a list of companies, nonprofits, foundations, grants or other records, try find_ready_lists and list_sample first."
)

agent = Agent(tools=ALL_TOOLS, system_prompt=SYSTEM)  # Strands' default model on Amazon Bedrock

if __name__ == "__main__":
    agent(" ".join(sys.argv[1:]) or "What changed in the latest PostgreSQL release? Cite the release notes.")
