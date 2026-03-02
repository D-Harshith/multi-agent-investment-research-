"""Streamlit frontend for the Investment Research System."""

import streamlit as st
import requests
import time

API_BASE = "http://localhost:8000"

st.set_page_config(page_title="AI Investment Research", layout="wide", page_icon="📈")

st.title("📈 Multi-Agent Investment Research System")
st.caption("Powered by CrewAI + LangGraph + MCP")

with st.sidebar:
    st.header("Research Configuration")
    ticker = st.text_input("Ticker Symbol", value="AAPL", max_chars=5).upper()
    depth = st.selectbox("Research Depth", ["quick", "standard", "deep"], index=1)

    st.markdown("---")
    st.markdown(
        "**Agents:**\n"
        "- 🔍 Market Analyst\n"
        "- ⚠️ Risk Assessor\n"
        "- 📰 News Analyst\n"
        "- 📝 Report Generator"
    )

    generate = st.button("🚀 Generate Report", type="primary", use_container_width=True)

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Research Report")
    report_placeholder = st.empty()

with col2:
    st.subheader("Agent Reasoning Trace")
    trace_placeholder = st.empty()

if generate:
    with st.spinner(f"Submitting research request for {ticker}..."):
        try:
            resp = requests.post(
                f"{API_BASE}/research",
                json={"ticker": ticker, "research_depth": depth}
            )
            resp.raise_for_status()
            job = resp.json()
            job_id = job["job_id"]

            st.info(f"Job submitted: {job_id}")

            progress_bar = st.progress(0, text="Research in progress...")
            progress = 0

            while True:
                time.sleep(3)
                status_resp = requests.get(f"{API_BASE}/status/{job_id}")
                status_data = status_resp.json()

                traces = status_data.get("agent_traces", [])
                if traces:
                    trace_md = ""
                    for tr in traces:
                        trace_md += f"**{tr['agent']}** ({tr['timestamp'][:19]})\n\n"
                        trace_md += f"> {tr['action']}\n\n---\n\n"
                    trace_placeholder.markdown(trace_md)

                progress = min(progress + 10, 90)
                progress_bar.progress(progress, text=f"Status: {status_data['status']}")

                if status_data["status"] in ["completed", "failed"]:
                    break

            progress_bar.progress(100, text="Complete!")

            if status_data["status"] == "completed":
                report_placeholder.markdown(status_data.get("report", "No report generated"))
                st.success("Research completed!")

                st.download_button(
                    "📥 Download Report",
                    data=status_data.get("report", ""),
                    file_name=f"{ticker}_research_report.md",
                    mime="text/markdown"
                )
            else:
                st.error(f"Research failed: {status_data.get('errors', ['Unknown error'])}")

        except requests.exceptions.ConnectionError:
            st.error("Cannot connect to API. Make sure the FastAPI server is running.")
        except Exception as e:
            st.error(f"Error: {str(e)}")

st.markdown("---")
st.subheader("Past Reports")
try:
    reports_resp = requests.get(f"{API_BASE}/reports")
    if reports_resp.status_code == 200:
        reports = reports_resp.json()
        if reports:
            for r in reports[:10]:
                status_emoji = "✅" if r["status"] == "completed" else "⏳" if r["status"] == "queued" else "❌"
                st.markdown(f"{status_emoji} **{r['ticker']}** — {r['status']} — {r['created_at'][:19]}")
        else:
            st.caption("No reports yet. Generate your first one above!")
except Exception:
    st.caption("Start the API server to see past reports.")
