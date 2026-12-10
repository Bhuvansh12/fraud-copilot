import streamlit as st
import pandas as pd
import networkx as nx
from pyvis.network import Network
import streamlit.components.v1 as components
import datetime

from step2_graph_engine import build_knowledge_graph, scan_for_fraud, get_subgraph_context
from step3_ai_copilot import generate_forensic_report

st.set_page_config(page_title="GraphRAG Fraud Investigation", layout="wide", page_icon="🕵️‍♂️")

st.title("🕵️‍♂️ GraphRAG-Powered Financial Fraud Investigation Copilot")
st.markdown("Automated detection and explainable investigation of multi-hop UPI fraud rings.")

@st.cache_resource
def get_graph():
    return build_knowledge_graph()

try:
    G = get_graph()
    flagged = scan_for_fraud(G)
except Exception as e:
    st.error(f"Error loading graph data: {e}")
    st.stop()

# --- SIDEBAR ---
st.sidebar.header("🔍 Investigation Workbench")

# Filter by fraud type
typology_filter = st.sidebar.selectbox(
    "Filter Flagged by Typology:",
    options=["All Fraud Rings", "Circular Money Loop", "Smurfing Fan-In", "Shared Collusive IMEI"]
)

filtered_flagged = flagged
if typology_filter != "All Fraud Rings":
    keyword = typology_filter.split()[0]
    filtered_flagged = [f for f in flagged if keyword.lower() in f["reasons"].lower()]

account_options = [f"{f['upi_id']} (Risk: {f['risk_score']})" for f in filtered_flagged] if filtered_flagged else ["No matching accounts"]
selected_option = st.sidebar.selectbox("Select Target Account:", options=account_options)
selected_upi = selected_option.split(" (Risk:")[0] if " (Risk:" in selected_option else "mule_a@ybl"

st.sidebar.markdown("---")
generate_btn = st.sidebar.button("🤖 Generate Official SAR Report", type="primary")

# --- MAIN LAYOUT ---
if flagged:
    target_info = next((f for f in flagged if f["upi_id"] == selected_upi), None)
    score = target_info["risk_score"] if target_info else 50

    # 1. Visual Risk Meter Banner
    col_m1, col_m2, col_m3 = st.columns([1, 1, 2])
    with col_m1:
        if score >= 70:
            st.error(f"🚨 CRITICAL RISK SCORE: {score}/100")
        elif score >= 50:
            st.warning(f"⚠️ HIGH RISK SCORE: {score}/100")
        else:
            st.info(f"ℹ️ MODERATE RISK SCORE: {score}/100")
    with col_m2:
        reasons_text = target_info["reasons"] if target_info else "Manual Inspection"
        st.metric("Triggered Rules", reasons_text.split(" | ")[0])
    with col_m3:
        st.metric("Connected Subgraph Entities", len(nx.single_source_shortest_path_length(G.to_undirected(), selected_upi, cutoff=2)))

col1, col2 = st.columns([1.3, 1])

with col1:
    st.subheader(f"🌐 2-Hop Visual Graph: `{selected_upi}`")
    undirected = G.to_undirected()
    nodes = list(nx.single_source_shortest_path_length(undirected, selected_upi, cutoff=2).keys())
    subgraph = G.subgraph(nodes)

    net = Network(height="520px", width="100%", bgcolor="#0e1117", font_color="white", directed=True)
    for node in subgraph.nodes():
        node_type = G.nodes[node].get("node_type", "UPI_ACCOUNT")
        if node == selected_upi:
            color = "#ff4b4b"
        elif node_type == "DEVICE_IMEI":
            color = "#ffa500"
        elif node_type == "SPAM_PHONE":
            color = "#9c27b0"
        else:
            color = "#1f77b4"
        net.add_node(node, label=node, color=color, title=f"Type: {node_type}")

    for u, v, data in subgraph.edges(data=True):
        rel = data.get("relation", "")
        amt = data.get("amount", "")
        label = f"Rs.{amt}" if amt else rel
        net.add_edge(u, v, title=label, label=label if rel == "TRANSFERRED_TO" else "")

    net.save_graph("graph.html")
    with open("graph.html", "r", encoding="utf-8") as f:
        components.html(f.read(), height=540)

with col2:
    st.subheader("📋 Explainable Graph Evidence")
    ctx_md = get_subgraph_context(G, selected_upi)
    st.markdown(ctx_md)

# --- AI REPORT SECTION ---
if generate_btn or selected_upi:
    st.markdown("---")
    st.subheader("🤖 Automated Suspicious Activity Report (SAR)")
    with st.spinner("Analyzing multi-hop topology and synthesizing compliance report..."):
        report = generate_forensic_report(ctx_md, selected_upi)
        st.markdown(report)

        # Download button for compliance
        st.download_button(
            label="📥 Download SAR Report (Markdown)",
            data=report,
            file_name=f"SAR_Report_{selected_upi.replace('@', '_')}_{datetime.date.today()}.md",
            mime="text/markdown"
        )
