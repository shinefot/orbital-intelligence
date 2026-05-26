import anthropic
import json
from datetime import datetime

# ── ANALYST AGENT ─────────────────────────────────────────────
# Single responsibility: read Scout's findings, score each one,
# extract structured intelligence, flag high-signal items.
# Uses true function calling for guaranteed typed output.

client = anthropic.Anthropic()

SIGNAL_TYPES = [
    "funding_announcement",
    "technical_breakthrough",
    "partnership_or_acquisition",
    "regulatory_filing",
    "product_launch",
    "market_analysis",
    "company_news",
    "geopolitical_development",
    "economics_insight"
]

tools = [
    {
        "name": "analyse_finding",
        "description": "Analyse a research finding and extract structured intelligence about the orbital data center space",
        "input_schema": {
            "type": "object",
            "properties": {
                "relevance_score": {
                    "type": "integer",
                    "description": "1-10 relevance to orbital data centers. 10=directly about orbital data centers, 7-9=closely related space computing, 4-6=tangentially related, 1-3=low relevance"
                },
                "signal_type": {
                    "type": "string",
                    "enum": SIGNAL_TYPES,
                    "description": "What type of signal is this?"
                },
                "companies_mentioned": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Company names mentioned"
                },
                "key_facts": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "3-5 most important specific facts — include numbers, dates, names"
                },
                "why_it_matters": {
                    "type": "string",
                    "description": "One sentence: why does this matter for the orbital data center space?"
                },
                "flag_high_priority": {
                    "type": "boolean",
                    "description": "True if this is breaking news or a major signal needing immediate attention"
                },
                "related_technologies": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Technologies mentioned e.g. OISL, radiation-tolerant silicon, space solar"
                }
            },
            "required": ["relevance_score", "signal_type", "key_facts", "why_it_matters", "flag_high_priority"]
        }
    }
]

def analyse_single_finding(finding):
    """Analyse one finding using Claude function calling."""

    prompt = f"""You are an intelligence analyst specialising in the orbital data center industry.

Analyse this research finding and extract structured intelligence:

Query that found this: {finding.get('query', '')}
Content: {finding.get('snippet', '')[:2000]}

Extract the most important intelligence relevant to orbital data centers, 
space computing infrastructure, and related technologies."""

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1000,
        tools=tools,
        tool_choice={"type": "tool", "name": "analyse_finding"},
        messages=[{"role": "user", "content": prompt}]
    )

    for block in response.content:
        if block.type == "tool_use":
            analysis = block.input
            analysis["original_query"] = finding.get("query", "")
            analysis["original_snippet"] = finding.get("snippet", "")[:500]
            analysis["retrieved_at"] = finding.get("retrieved_at", "")
            return analysis

    return None

def run_analyst(findings, verbose=True):
    """
    Run the Analyst Agent on Scout's findings.
    Returns findings sorted by relevance with high-priority items flagged.
    """
    if verbose:
        print("\n🔍 ANALYST AGENT — Orbital Intelligence")
        print(f"Analysing {len(findings)} findings via function calling")
        print("─" * 55)

    analysed = []

    for i, finding in enumerate(findings):
        if verbose:
            print(f"\n[{i+1:02d}/{len(findings)}] {finding.get('query', '')[:60]}")

        analysis = analyse_single_finding(finding)

        if analysis:
            analysed.append(analysis)
            if verbose:
                score = analysis.get('relevance_score', 0)
                signal = analysis.get('signal_type', '')
                priority = " 🚨 HIGH PRIORITY" if analysis.get('flag_high_priority') else ""
                companies = ', '.join(analysis.get('companies_mentioned', [])[:3])
                print(f"         Score: {score}/10 | {signal}{priority}")
                if companies:
                    print(f"         Companies: {companies}")

    # Sort by relevance
    analysed.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)

    high_priority = [a for a in analysed if a.get('flag_high_priority')]
    high_relevance = [a for a in analysed if a.get('relevance_score', 0) >= 7]

    if verbose:
        print(f"\n✓ Analyst complete.")
        print(f"  High priority:  {len(high_priority)}")
        print(f"  High relevance: {len(high_relevance)}")
        print(f"  Total analysed: {len(analysed)}")

    return {
        "all_findings": analysed,
        "high_priority": high_priority,
        "high_relevance": high_relevance,
        "total_count": len(analysed),
        "analysed_at": datetime.now().isoformat()
    }

if __name__ == "__main__":
    try:
        with open("scout_output.json", "r") as f:
            findings = json.load(f)
        print(f"Loaded {len(findings)} findings from scout_output.json")
    except FileNotFoundError:
        print("No scout_output.json found. Run scout.py first!")
        exit()

    results = run_analyst(findings, verbose=True)

    with open("analyst_output.json", "w") as f:
        json.dump(results, f, indent=2)

    print(f"\n💾 Saved to analyst_output.json")
    print(f"\n── TOP FINDINGS ─────────────────────────────────────")
    for item in results["high_relevance"][:3]:
        print(f"\nScore:   {item['relevance_score']}/10")
        print(f"Type:    {item['signal_type']}")
        print(f"Query:   {item['original_query'][:60]}")
        print(f"Matters: {item['why_it_matters']}")
        facts = item.get('key_facts', [])
        if facts:
            print(f"Facts:   {facts[0]}")