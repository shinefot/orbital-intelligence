import os
import json
import anthropic
from datetime import datetime

# ── SCOUT AGENT v3 ─────────────────────────────────────────────
# Currently using Anthropic built-in web search.
# To swap to Google Custom Search API:
#   1. Replace the google_search() function below with the requests call
#   2. Set GOOGLE_API_KEY and GOOGLE_SEARCH_ENGINE_ID env vars
#   3. Change search_single_query() to call google_search() instead
#   Full Google implementation saved in scout_google.py for reference.
# ──────────────────────────────────────────────────────────────

client = anthropic.Anthropic()

SEARCH_QUERIES = [
    '"Lumen Orbit" satellite data center',
    '"Starcloud" orbital computing startup',
    '"Vast Space" data center habitation module',
    '"Axiom Space" computing infrastructure',
    '"ThinkOrbital" space manufacturing platform',
    'optical inter-satellite links OISL startup',
    'radiation tolerant computing space hardware',
    'satellite onboard AI inference edge processing',
    '"in-space computing" power solar array watts',
    'orbital data center startup 2026',
    'orbital computing startup Series A funding 2026',
    'space infrastructure venture capital 2026',
    'Starship launch cost per kilogram 2026 data center',
    'terrestrial data center energy crisis space alternative',
    '"compute in space" vs cloud economics comparison',
    'SpaceX space solar power capacity orbital infrastructure 2026',
    'FCC filing satellite computing license 2026',
    'China orbital computing satellite infrastructure',
    'satellite computing edge infrastructure funding 2026',
    'space edge computing AWS Azure Google partnership',
    '"a16z" OR "Andreessen" space computing investment',
]

def search_single_query(query):
    """
    Search using Anthropic's built-in web search.
    ── SWAP POINT ──────────────────────────────────────────────
    To switch to Google, replace this function body with:

    import requests
    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        "key": os.environ.get("GOOGLE_API_KEY"),
        "cx": os.environ.get("GOOGLE_SEARCH_ENGINE_ID"),
        "q": query,
        "num": 5,
        "dateRestrict": "m3",
        "sort": "date"
    }
    response = requests.get(url, params=params, timeout=10)
    data = response.json()
    return [{
        "title": item.get("title", ""),
        "url": item.get("link", ""),
        "snippet": item.get("snippet", ""),
        "source": item.get("displayLink", ""),
        "query": query,
        "retrieved_at": datetime.now().isoformat()
    } for item in data.get("items", [])]
    ── END SWAP POINT ──────────────────────────────────────────
    """
    try:
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=2000,
            tools=[{"type": "web_search_20250305", "name": "web_search"}],
            messages=[{
                "role": "user",
                "content": f"""Search for the most recent news and developments about: {query}

Focus on results from 2025-2026. Return key facts, company names, funding amounts, 
and technical developments you find. Be specific and include dates where available."""
            }]
        )

        full_text = ""
        for block in response.content:
            if hasattr(block, 'text') and block.text:
                full_text += block.text

        if full_text:
            return [{
                "title": query,
                "url": "",
                "snippet": full_text,
                "source": "anthropic_web_search",
                "query": query,
                "retrieved_at": datetime.now().isoformat()
            }]
        return []

    except Exception as e:
        print(f"    ⚠ Search error for '{query}': {e}")
        return []

def run_scout(verbose=True):
    """
    Run the Scout Agent.
    Executes all 21 queries and returns structured findings
    for the Analyst Agent to process.
    """
    if verbose:
        print("\n🔭 SCOUT AGENT — Orbital Intelligence")
        print(f"Search engine: Anthropic built-in web search")
        print(f"Queries: {len(SEARCH_QUERIES)} | Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        print("─" * 55)

    all_findings = []

    for i, query in enumerate(SEARCH_QUERIES):
        if verbose:
            print(f"\n[{i+1:02d}/{len(SEARCH_QUERIES)}] {query}")

        results = search_single_query(query)
        all_findings.extend(results)

        if verbose:
            if results:
                preview = results[0]['snippet'][:120].replace('\n', ' ')
                print(f"         ✓ {preview}...")
            else:
                print(f"         — No results")

    if verbose:
        print("\n" + "─" * 55)
        print(f"✓ Scout complete.")
        print(f"  Queries run:    {len(SEARCH_QUERIES)}")
        print(f"  Total findings: {len(all_findings)}")

    return all_findings

if __name__ == "__main__":
    findings = run_scout(verbose=True)

    with open("scout_output.json", "w") as f:
        json.dump(findings, f, indent=2)

    print(f"\n💾 Saved to scout_output.json")
    print(f"\n── SAMPLE RESULTS ───────────────────────────────────")
    for f in findings[:2]:
        print(f"\nQuery:   {f['query']}")
        print(f"Content: {f['snippet'][:300]}...")