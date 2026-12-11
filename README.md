# tiny-agent

A small AI agent in about 100 lines of Python, built without any agent framework. You ask it a question about a stock, and Claude decides what data to look up before it answers.

I'm a business student building my AI skills. I built this to understand how agents actually work: the loop where the model picks a tool, my code runs it, and the result goes back to the model. Unlike my [watchlist-brief](https://github.com/ZackHalldev/watchlist-brief) project, which follows the same steps every day, here Claude decides the steps.

![Example run](docs/example.png)

## How it works

1. You ask a question from the terminal.
2. Claude reads the question and the list of tools, and decides which ones it needs.
3. `agent.py` runs those tools and sends the results back to Claude.
4. This repeats until Claude has enough to answer, or hits the 10-turn limit.

For "Which had a better day, AMD or NVDA, and why?", Claude asked for both quotes and both news feeds in its first turn, then answered in its second.

## Tools

- `get_quote`: the latest price and today's percent change for a US stock, from Finnhub.
- `get_news`: up to 5 headlines about a company from the last 2 days, from Finnhub.

## Run it

```
git clone https://github.com/ZackHalldev/tiny-agent.git
cd tiny-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your `ANTHROPIC_API_KEY` and `FINNHUB_API_KEY`, then:

```
python agent.py "Which had a better day, AMD or NVDA, and why?"
```

## Limitations

- The news comes from one source and is often off-topic. Asked about NVDA, it returned headlines about IPOs and Berkshire Hathaway. Better tools, like web search, would give better answers.
- The agent stops after 10 turns (`MAX_TURNS`), so it can't loop forever and run up API costs.