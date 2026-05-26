# Orbital Intelligence

A three-agent AI system that generates daily intelligence briefings on the orbital data center space. Built for serious industry tracking — not a toy project.

![Python](https://img.shields.io/badge/Python-3.12-blue) ![Claude API](https://img.shields.io/badge/Claude-Sonnet-orange) ![Streamlit](https://img.shields.io/badge/Streamlit-1.57-red)

## What it does

Click one button. Three AI agents run in sequence — Scout searches 21 targeted queries, Analyst scores and extracts structured intelligence from every finding, Economist synthesises the market picture. A full briefing is generated in 3-4 minutes covering breaking news, high-priority signals, market economics, company landscape, and a specific watch list of upcoming catalysts.

## Agent architecture

The system is built as three independent, modular agents. Each agent has a single responsibility, accepts a defined input, and returns a defined output. This means any agent can be upgraded, replaced, or repointed at a different data source without touching the others.

### Scout Agent (scout.py)
Runs 21 targeted search queries covering five angles of the orbital data center space:

- **Company-specific** — Starcloud (formerly Lumen Orbit), Axiom Space, Vast Space, ThinkOrbital
- **Technology** — optical inter-satellite links (OISL), radiation-tolerant silicon, in-space computing power, space solar capacity
- **Funding and investment** — Series A activity, venture capital, a16z and Andreessen Horowitz space investments
- **Economics and market** — Starship launch costs per kilogram, terrestrial data center energy crisis, compute-in-space vs cloud cost comparisons, SpaceX space solar power capacity
- **Regulatory and geopolitical** — FCC satellite computing license filings, China orbital computing infrastructure

The Scout is search-engine agnostic. It currently uses Anthropic's built-in web search tool. Google Custom Search API is fully configured (API key, Search Engine ID, 17 curated specialist sources) and ready to swap in by changing a single function — see the swap comment block in scout.py. This is a deliberate architectural decision: the search layer is decoupled from the intelligence layer.

Returns a list of findings, each with title, snippet, source, query, and timestamp.

### Analyst Agent (analyst.py)
Takes every finding from the Scout and analyses it using Claude's tool use API with true function calling. For each finding, the Analyst calls the analyse_finding() tool which returns a guaranteed typed object containing:

- **relevance_score** (integer 1-10) — how directly relevant to orbital data centers
- **signal_type** (enum) — one of: funding_announcement, technical_breakthrough, partnership_or_acquisition, regulatory_filing, product_launch, market_analysis, company_news, geopolitical_development, economics_insight
- **companies_mentioned** (array of strings) — company names extracted
- **key_facts** (array of strings) — 3-5 specific facts with numbers, dates, and named entities
- **why_it_matters** (string) — one sentence explaining strategic significance
- **flag_high_priority** (boolean) — true for breaking news or major signals
- **related_technologies** (array of strings) — technologies referenced

All fields are enforced by the tool use schema at the API level — not prompt-level suggestions. Claude cannot return a differently shaped object. Findings are sorted by relevance score descending before being passed to the Economist.

Uses claude-haiku for cost efficiency — high volume of calls (one per finding) where structured extraction matters more than deep reasoning.

### Economist Agent (economist.py)
Synthesises across all scored and sorted findings to produce the full economic picture. Uses true function calling via the synthesise_economics() tool to return a guaranteed typed object containing:

- **market_stage** (enum) — pre_commercial, early_commercial, growth, or mature
- **total_funding_tracked** (string) — aggregate funding identified across companies
- **key_investors** (array) — notable investors active in the space
- **cost_to_compute_trend** (enum) — improving, stable, worsening, or unknown
- **key_economic_drivers** (array) — main forces accelerating the market
- **key_economic_barriers** (array) — main obstacles to growth
- **companies_by_stage** (object) — companies categorised as funded_and_building, early_stage, or established_players
- **weekly_outlook** (string) — 2-3 sentence economic synthesis for the current week
- **watch_list** (array) — 3-5 specific upcoming catalysts to monitor with reasoning

Uses claude-sonnet rather than claude-haiku — this is a deliberate model selection decision. The Scout and Analyst run at high volume (21 + 21 API calls) where Haiku's speed and cost efficiency are optimal. The Economist runs once and needs stronger synthesis reasoning across many inputs — Sonnet's superior reasoning justifies the higher cost for this single call.

## Model selection strategy

This is one of the most important engineering decisions in the system:

- **claude-haiku** for Scout searches and Analyst extraction — fast, cheap, accurate for structured tasks
- **claude-sonnet** for Economist synthesis — slower, more expensive, but meaningfully better at synthesising complex multi-source intelligence into coherent economic narrative

Knowing when to use which model is a core AI engineering skill. Using Sonnet for everything would work but cost 5x more per run. Using Haiku for everything would be cheaper but produce weaker economic synthesis.

## Search engine modularity

The Scout currently uses Anthropic's built-in web search. Google Custom Search API is fully configured and ready to swap in:

- Google Cloud project: orbital-intelligence
- Search Engine ID: configured with 17 specialist sources (SpaceNews, Via Satellite, Payload Space, Ars Technica, FT, Reuters, Bloomberg, Wired, NASASpaceflight, r/space, r/spacex, a16z blog, FCC, SEC, and others)
- API key: configured with Custom Search API restriction
- Date filtering: last 3 months, sorted by recency

To swap: replace the search_single_query() function body in scout.py with the Google implementation in the swap comment block. Zero changes required in analyst.py or economist.py.

## AI concepts demonstrated

- **Multi-agent architecture** — three specialised agents with single responsibilities
- **Modular design** — search engine, AI model, and output format are all independently swappable
- **True function calling** — Claude tool use API with typed input schemas enforced at API level
- **Model selection strategy** — different models chosen per agent based on task requirements and cost
- **Agentic orchestration** — typed outputs from each agent feed directly into the next
- **Real-time web intelligence** — live search results, not cached data

## Tech stack

- Python 3.12
- Anthropic Claude API (claude-haiku-4-5 for Scout and Analyst, claude-sonnet-4-6 for Economist)
- Anthropic built-in web search tool
- Google Custom Search API (configured, ready to activate)
- Streamlit for the web interface
- Requests for HTTP calls

## Setup
git clone https://github.com/shinefot/orbital-intelligence
cd orbital-intelligence
python -m venv venv
venv\Scripts\activate
pip install anthropic streamlit requests
setx ANTHROPIC_API_KEY "your-key-here"
streamlit run app.py

## Daily usage

Double-click launch.bat on your Desktop. It activates the environment, sets all API keys, and opens the browser automatically. Click Run Morning Briefing for fresh intelligence or Load last briefing to read the cached version throughout the day.