import anthropic
import json
from datetime import datetime

# ── ECONOMIST AGENT ────────────────────────────────────────────
# Single responsibility: take Analyst's scored findings and
# synthesise the economic picture — costs, market structure,
# investment trends, and the cost-to-compute thesis.

client = anthropic.Anthropic()

tools = [
    {
        "name": "synthesise_economics",
        "description": "Synthesise economic intelligence about the orbital data center market",
        "input_schema": {
            "type": "object",
            "properties": {
                "market_stage": {
                    "type": "string",
                    "enum": ["pre_commercial", "early_commercial", "growth", "mature"],
                    "description": "Current stage of the orbital data center market"
                },
                "total_funding_tracked": {
                    "type": "string",
                    "description": "Total funding amounts identified across all companies"
                },
                "key_investors": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Notable investors active in this space"
                },
                "cost_to_compute_trend": {
                    "type": "string",
                    "enum": ["improving", "stable", "worsening", "unknown"],
                    "description": "Direction of orbital vs terrestrial cost-to-compute ratio"
                },
                "key_economic_drivers": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Main economic forces shaping the market"
                },
                "key_economic_barriers": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Main economic barriers to growth"
                },
                "companies_by_stage": {
                    "type": "object",
                    "properties": {
                        "funded_and_building": {"type": "array", "items": {"type": "string"}},
                        "early_stage": {"type": "array", "items": {"type": "string"}},
                        "established_players": {"type": "array", "items": {"type": "string"}}
                    },
                    "description": "Companies categorised by development stage"
                },
                "weekly_outlook": {
                    "type": "string",
                    "description": "2-3 sentence economic outlook for the orbital data center space this week"
                },
                "watch_list": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "3-5 specific things to watch for in coming weeks"
                }
            },
            "required": ["market_stage", "cost_to_compute_trend", "key_economic_drivers", "key_economic_barriers", "weekly_outlook", "watch_list"]
        }
    }
]

def run_economist(analyst_results, verbose=True):
    """
    Run the Economist Agent on Analyst's findings.
    Synthesises the economic picture across all findings.
    """
    if verbose:
        print("\n📊 ECONOMIST AGENT — Orbital Intelligence")
        print("Synthesising economic intelligence...")
        print("─" * 55)

    # Prepare findings summary for Claude
    high_relevance = analyst_results.get("high_relevance", [])
    all_findings = analyst_results.get("all_findings", [])

    findings_text = ""
    for f in all_findings[:15]:  # Top 15 findings
        findings_text += f"\n---\n"
        findings_text += f"Query: {f.get('original_query', '')}\n"
        findings_text += f"Score: {f.get('relevance_score', 0)}/10\n"
        findings_text += f"Type: {f.get('signal_type', '')}\n"
        findings_text += f"Key facts: {', '.join(f.get('key_facts', []))}\n"
        findings_text += f"Companies: {', '.join(f.get('companies_mentioned', []))}\n"
        findings_text += f"Why it matters: {f.get('why_it_matters', '')}\n"

    prompt = f"""You are an economist specialising in emerging space infrastructure markets.

Based on the following intelligence gathered today about the orbital data center space,
synthesise the economic picture — funding landscape, market stage, cost trends,
key drivers and barriers, and what to watch.

INTELLIGENCE GATHERED:
{findings_text}

Today's date: {datetime.now().strftime('%B %d, %Y')}

Provide a rigorous economic synthesis based only on what the intelligence shows."""

    response = client.messages.create(
        model="claude-sonnet-4-6",  # Use Sonnet for better synthesis
        max_tokens=2000,
        tools=tools,
        tool_choice={"type": "tool", "name": "synthesise_economics"},
        messages=[{"role": "user", "content": prompt}]
    )

    for block in response.content:
        if block.type == "tool_use":
            economics = block.input
            economics["synthesised_at"] = datetime.now().isoformat()
            economics["findings_analysed"] = len(all_findings)

            if verbose:
                print(f"\n✓ Economist complete.")
                print(f"  Market stage:    {economics.get('market_stage', '')}")
                print(f"  Cost trend:      {economics.get('cost_to_compute_trend', '')}")
                print(f"  Funding tracked: {economics.get('total_funding_tracked', 'N/A')}")
                print(f"\n  Weekly outlook:")
                print(f"  {economics.get('weekly_outlook', '')}")
                print(f"\n  Watch list:")
                for item in economics.get('watch_list', []):
                    print(f"  → {item}")

            return economics

    return {}

if __name__ == "__main__":
    try:
        with open("analyst_output.json", "r") as f:
            analyst_results = json.load(f)
        print(f"Loaded analyst results: {analyst_results['total_count']} findings")
    except FileNotFoundError:
        print("No analyst_output.json found. Run analyst.py first!")
        exit()

    economics = run_economist(analyst_results, verbose=True)

    with open("economist_output.json", "w") as f:
        json.dump(economics, f, indent=2)

    print(f"\n💾 Saved to economist_output.json")