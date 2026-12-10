import networkx as nx
import pandas as pd

def build_knowledge_graph(csv_path="transactions.csv"):
    df = pd.read_csv(csv_path)
    G = nx.MultiDiGraph()

    # Handle flexible column names in case step1 used slightly different headers
    cols = df.columns
    s_col = "sender_upi" if "sender_upi" in cols else cols[1]
    r_col = "receiver_upi" if "receiver_upi" in cols else cols[2]
    amt_col = "amount" if "amount" in cols else cols[3]
    ts_col = "timestamp" if "timestamp" in cols else cols[4]
    imei_col = "device_imei" if "device_imei" in cols else (cols[5] if len(cols) > 5 else None)
    spam_col = "spam_caller" if "spam_caller" in cols else (cols[6] if len(cols) > 6 else None)

    for idx, row in df.iterrows():
        s = str(row["sender_upi"])
        r = str(row["receiver_upi"])
        amt = float(row["amount"]) if "amount" in df.columns and pd.notna(row["amount"]) else 0.0
        ts = str(row["timestamp"]) if "timestamp" in df.columns else ""
        tx_id = str(row["tx_id"]) if "tx_id" in df.columns else f"TX_{idx}"

        G.add_node(s, node_type="UPI_ACCOUNT")
        G.add_node(r, node_type="UPI_ACCOUNT")
        G.add_edge(s, r, relation="TRANSFERRED_TO", amount=amt, tx_id=tx_id, timestamp=ts)

        if imei_col and pd.notna(row[imei_col]) and str(row[imei_col]) != "NONE":
            imei = str(row[imei_col])
            G.add_node(imei, node_type="DEVICE_IMEI")
            # Link the IMEI to the SENDER (the account that actually used the device).
            # Linking to the receiver would make shared-IMEI detection impossible
            # when multiple senders converge on one receiver.
            G.add_edge(s, imei, relation="LOGGED_IN_ON", timestamp=ts)

        if spam_col and pd.notna(row[spam_col]) and str(row[spam_col]) not in ["NONE", "", "nan"]:
            caller = str(row[spam_col])
            G.add_node(caller, node_type="SPAM_PHONE")
            G.add_edge(caller, s, relation="PHISHING_CALL_TO", timestamp=ts)

    return G

def scan_for_fraud(G):
    tx_graph = nx.DiGraph()
    for u, v, data in G.edges(data=True):
        if data.get("relation") == "TRANSFERRED_TO":
            tx_graph.add_edge(u, v, amount=data.get("amount", 0))

    # Pure NetworkX in-degree centrality (no scipy dependency required)
    in_degrees = dict(tx_graph.in_degree())
    max_in = max(in_degrees.values()) if in_degrees else 1
    pagerank = {node: deg / max_in for node, deg in in_degrees.items()}
    # Fast strongly connected components for circular loop detection
    sccs = list(nx.strongly_connected_components(tx_graph))
    cycle_nodes = {node for scc in sccs if len(scc) > 1 for node in scc}

    shared_imeis = {}
    for node, data in G.nodes(data=True):
        if data.get("node_type") == "DEVICE_IMEI":
            connected_upis = list(set(G.predecessors(node)))
            if len(connected_upis) > 1:
                for u in connected_upis:
                    shared_imeis[u] = (node, len(connected_upis))

    results = []
    for node, data in G.nodes(data=True):
        if data.get("node_type") != "UPI_ACCOUNT":
            continue

        score = 0
        reasons = []

        if node in cycle_nodes:
            score += 55
            reasons.append("Circular Money Laundering Loop")

        in_tx = [d for _, _, _, d in G.in_edges(node, data=True, keys=True) if d.get("relation") == "TRANSFERRED_TO"]
        if len(in_tx) >= 8:
            total_in = sum(float(d.get("amount", 0) or 0) for d in in_tx if pd.notna(d.get("amount")))
            score += 50
            reasons.append(f"Smurfing Fan-In ({len(in_tx)} inflows, Rs.{total_in:,.2f})")

        if node in shared_imeis:
            imei_id, count = shared_imeis[node]
            score += 45
            reasons.append(f"Shared Collusive IMEI ({imei_id} across {count} accounts)")

        pr_score = pagerank.get(node, 0) * 100
        if pr_score > 30:
            score += 20
            reasons.append(f"High In-Degree Centrality ({pr_score:.1f}%)")

        if score >= 40:
            results.append({
                "upi_id": node,
                "risk_score": min(score, 99),
                "reasons": " | ".join(reasons)
            })

    return sorted(results, key=lambda x: x["risk_score"], reverse=True)

def get_subgraph_context(G, upi_id, hops=2):
    if upi_id not in G:
        return f"Entity '{upi_id}' not found in the Knowledge Graph."

    undirected = G.to_undirected()
    ego_nodes = nx.single_source_shortest_path_length(undirected, upi_id, cutoff=hops).keys()
    subG = G.subgraph(ego_nodes)

    lines = [
        f"### 2-Hop Knowledge Graph Context for Target: `{upi_id}`",
        f"- **Total Connected Entities in 2-Hop Subgraph:** {subG.number_of_nodes()}",
        f"- **Total Directed Relationships:** {subG.number_of_edges()}\n",
        "#### Directed Graph Edges (Chronological Evidence):"
    ]

    for u, v, k, data in subG.edges(data=True, keys=True):
        rel = data.get("relation")
        ts = data.get("timestamp", "")
        tx_id = data.get("tx_id", "TX")
        if rel == "TRANSFERRED_TO":
            amt_val = data.get("amount", 0)
            lines.append(f"- `[TX {tx_id}]` **{u}** --(TRANSFERRED Rs.{amt_val:,.2f} at {ts})--> **{v}**")
        elif rel == "LOGGED_IN_ON":
            lines.append(f"- `[DEVICE]` Account **{u}** --(LOGGED_IN_ON)--> Shared Hardware **{v}**")
        elif rel == "PHISHING_CALL_TO":
            lines.append(f"- `[TELECOM SPAM]` Number **{u}** --(PHISHING_CALL_AT {ts})--> Victim **{v}**")

    return "\n".join(lines)