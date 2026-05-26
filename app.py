import streamlit as st
import json
from datetime import datetime
from scout import run_scout
from analyst import run_analyst
from economist import run_economist

# ── Page config ────────────────────────────────────────────────
st.set_page_config(
    page_title="Orbital Intelligence",
    page_icon="🛰️",
    layout="wide"
)

st.title("🛰️ Orbital Intelligence Briefing")
st.caption("Your daily briefing on the orbital data center space — powered by AI agents")

# ── Sidebar ────────────────────────────────────────────────────
with st.sidebar:
    st.header("Controls")
    run_btn = st.button("🚀 Run Morning Briefing", type="primary")
    st.divider()
    st.caption("Agent pipeline:")
    st.caption("1. 🔭 Scout — 21 searches")
    st.caption("2. 🔍 Analyst — scores & extracts")
    st.caption("3. 📊 Economist — synthesises")
    st.divider()

    # Load previous briefing if exists
    try:
        with open("economist_output.json") as f:
            cached = json.load(f)
        st.success(f"Last run: {cached.get('synthesised_at', '')[:10]}")
        if st.button("Load last briefing"):
            st.session_state.show_cached = True
    except FileNotFoundError:
        st.info("No previous briefing found")

# ── Main content ───────────────────────────────────────────────
if run_btn:
    st.session_state.show_cached = False

    # Run all three agents with progress
    progress = st.progress(0)
    status = st.empty()

    status.info("🔭 Scout Agent running — searching 21 queries...")
    findings = run_scout(verbose=False)
    progress.progress(33)

    status.info(f"🔍 Analyst Agent running — analysing {len(findings)} findings...")
    analyst_results = run_analyst(findings, verbose=False)
    progress.progress(66)

    status.info("📊 Economist Agent running — synthesising market picture...")
    economics = run_economist(analyst_results, verbose=False)
    progress.progress(100)

    status.success("✓ Briefing complete!")

    # Save results
    with open("scout_output.json", "w") as f:
        json.dump(findings, f, indent=2)
    with open("analyst_output.json", "w") as f:
        json.dump(analyst_results, f, indent=2)
    with open("economist_output.json", "w") as f:
        json.dump(economics, f, indent=2)

    st.session_state.economics = economics
    st.session_state.analyst_results = analyst_results

# ── Display briefing ───────────────────────────────────────────
def display_briefing(economics, analyst_results):
    st.divider()
    st.subheader(f"📋 Orbital Intelligence Briefing — {datetime.now().strftime('%B %d, %Y')}")

    # Market overview
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Market Stage", economics.get("market_stage", "").replace("_", " ").title())
    with col2:
        st.metric("Cost-to-Compute Trend", economics.get("cost_to_compute_trend", "").title())
    with col3:
        st.metric("Findings Analysed", economics.get("findings_analysed", 0))

    st.divider()

    # Weekly outlook
    st.subheader("📌 Weekly Outlook")
    st.info(economics.get("weekly_outlook", ""))

    # High priority items
    high_priority = analyst_results.get("high_priority", [])
    if high_priority:
        st.subheader("🚨 High Priority Signals")
        for item in high_priority:
            with st.expander(f"**{item.get('signal_type', '').replace('_', ' ').title()}** — {item.get('original_query', '')[:60]}"):
                st.write(f"**Why it matters:** {item.get('why_it_matters', '')}")
                st.write("**Key facts:**")
                for fact in item.get('key_facts', []):
                    st.write(f"• {fact}")
                companies = item.get('companies_mentioned', [])
                if companies:
                    st.write(f"**Companies:** {', '.join(companies)}")

    # Two column layout for drivers/barriers and watch list
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("⚡ Key Economic Drivers")
        for driver in economics.get("key_economic_drivers", []):
            st.write(f"✓ {driver}")

        st.subheader("🚧 Key Barriers")
        for barrier in economics.get("key_economic_barriers", []):
            st.write(f"✗ {barrier}")

    with col2:
        st.subheader("👁️ Watch List")
        for item in economics.get("watch_list", []):
            st.write(f"→ {item}")

        companies = economics.get("companies_by_stage", {})
        if companies:
            st.subheader("🏢 Companies by Stage")
            if companies.get("funded_and_building"):
                st.write("**Funded & Building:**")
                st.write(", ".join(companies["funded_and_building"]))
            if companies.get("early_stage"):
                st.write("**Early Stage:**")
                st.write(", ".join(companies["early_stage"]))

    # Top intelligence findings
    st.divider()
    st.subheader("🔍 Top Intelligence Findings")
    high_relevance = analyst_results.get("high_relevance", [])
    for item in high_relevance[:8]:
        score = item.get('relevance_score', 0)
        signal = item.get('signal_type', '').replace('_', ' ').title()
        query = item.get('original_query', '')[:60]
        with st.expander(f"**{score}/10** — {signal} | {query}"):
            st.write(f"**Why it matters:** {item.get('why_it_matters', '')}")
            facts = item.get('key_facts', [])
            if facts:
                st.write("**Key facts:**")
                for fact in facts:
                    st.write(f"• {fact}")
            technologies = item.get('related_technologies', [])
            if technologies:
                st.write(f"**Technologies:** {', '.join(technologies)}")

# Show results
if hasattr(st.session_state, 'economics') and not st.session_state.get('show_cached'):
    display_briefing(st.session_state.economics, st.session_state.analyst_results)

elif st.session_state.get('show_cached'):
    try:
        with open("economist_output.json") as f:
            economics = json.load(f)
        with open("analyst_output.json") as f:
            analyst_results = json.load(f)
        display_briefing(economics, analyst_results)
    except FileNotFoundError:
        st.error("Could not load previous briefing.")

else:
    st.info("👈 Click 'Run Morning Briefing' to generate your briefing")