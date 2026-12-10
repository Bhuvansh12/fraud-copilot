from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import networkx as nx
from pathlib import Path
import os

from backend.graph_engine import build_knowledge_graph, scan_for_fraud, get_subgraph_context
from step3_ai_copilot import generate_forensic_report

app = FastAPI(title="GraphRAG Fraud Copilot API")

# Enable CORS (useful for development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Resolve paths relative to this file
BASE_DIR = Path(__file__).resolve().parent.parent
PUBLIC_DIR = BASE_DIR / "frontend" / "public"

G = build_knowledge_graph()

# --- API Endpoints (Prefixed with /api) ---

@app.get("/api/scan")
async def scan():
    return scan_for_fraud(G)

class InvestigationRequest(BaseModel):
    upi_id: str

@app.post("/api/investigate")
async def investigate(req: InvestigationRequest):
    if req.upi_id not in G:
        raise HTTPException(status_code=404, detail="Entity not found")

    context_md = get_subgraph_context(G, req.upi_id)
    report = generate_forensic_report(context_md, req.upi_id)

    # Return graph data for frontend visualization
    undirected = G.to_undirected()
    nodes = list(nx.single_source_shortest_path_length(undirected, req.upi_id, cutoff=2).keys())
    subG = G.subgraph(nodes)

    nodes_data = [{"id": n, "type": G.nodes[n].get("node_type", "UPI_ACCOUNT")} for n in subG.nodes()]
    edges_data = [{"from": u, "to": v, "rel": d.get("relation")} for u, v, d in subG.edges(data=True)]

    return {
        "report": report,
        "nodes": nodes_data,
        "edges": edges_data
    }

# --- UI Serving ---

# Serve index.html at root
@app.get("/")
async def read_index():
    index_path = PUBLIC_DIR / "index.html"
    if not index_path.exists():
        return {"error": f"Frontend not found at {index_path}. Please ensure frontend/public/index.html exists."}
    return FileResponse(str(index_path))

# Mount static files (must be AFTER root route or it may intercept /)
if PUBLIC_DIR.exists():
    app.mount("/", StaticFiles(directory=str(PUBLIC_DIR)), name="ui")
