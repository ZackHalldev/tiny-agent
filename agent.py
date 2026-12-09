import json
import os
import sys
from datetime import date, timedelta

import anthropic
import requests
from dotenv import load_dotenv

load_dotenv()

MODEL = "claude-haiku-5-5"
MAX_TURNS = 10

TOOLS = [
    {
        "name": "get_quote",
        "description": "Get the latest price and today's percent change for a US-listed stock.",
        "input_schema": {
            "type": "object",
            "properties": {"symbol": {"type": "string", "description": "Ticker symbol, e.g. NVDA"}},
            "required": ["symbol"],
        },
    },
    {
        "name": "get_news",
        "description": "Get up to 5 recent headlines about a US-listed company from the last 2 days.",
        "input_schema": {
            "type": "object",
            "properties": {"symbol": {"type": "string", "description": "Ticker symbol, e.g. NVDA"}},
            "required": ["symbol"],
        },
    },
]


def finnhub(path, params):
    response = requests.get(
        f"https://finnhub.io/api/v1/{path}",
        params={**params, "token": os.environ["FINNHUB_API_KEY"]},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def get_quote(symbol):
    data = finnhub("quote", {"symbol": symbol})
    if not data.get("c"):
        return {"error": f"No quote found for {symbol}"}
    return {"symbol": symbol, "price": data["c"], "change_pct": data["dp"]}


def get_news(symbol):
    today = date.today()
    articles = finnhub("company-news", {
        "symbol": symbol,
        "from": (today - timedelta(days=2)).isoformat(),
        "to": today.isoformat(),
    })
    articles.sort(key=lambda a: a["datetime"], reverse=True)
    return [{"headline": a["headline"], "source": a["source"]} for a in articles[:5]]


def run_tool(name, args):
    if name == "get_quote":
        return get_quote(args["symbol"])
    if name == "get_news":
        return get_news(args["symbol"])
    return {"error": f"Unknown tool: {name}"}


def run_agent(question):
    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": question}]

    for turn in range(1, MAX_TURNS + 1):
        response = client.messages.create(
            model=MODEL,
            max_tokens=4096,
            tools=TOOLS,
            messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            return "".join(block.text for block in response.content if block.type == "text")

        results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"  [turn {turn}] -> {block.name}({block.input})")
                output = run_tool(block.name, block.input)
                results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(output),
                })
        messages.append({"role": "user", "content": results})

    return "Stopped: hit the turn limit."


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "Why did NVDA move today?"
    print(run_agent(question))