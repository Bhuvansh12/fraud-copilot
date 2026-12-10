import subprocess
import sys
import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown

from step2_graph_engine import build_knowledge_graph, scan_for_fraud, get_subgraph_context
from step3_ai_copilot import generate_forensic_report

app = typer.Typer(help="GraphRAG-Powered Financial Fraud Investigation Copilot")
console = Console()

@app.command()
def generate():
    """Step 1: Run step1_generate_data.py to create transactions.csv"""
    subprocess.run([sys.executable, "step1_generate_data.py"], check=True)
    console.print("[bold green]DONE: transactions.csv generated successfully![/bold green]")

@app.command()
def scan():
    """Step 2: Build Knowledge Graph and scan for multi-hop fraud rings."""
    console.print("[bold cyan]Building Multi-Hop Knowledge Graph from transactions.csv...[/bold cyan]")
    G = build_knowledge_graph()
    flagged = scan_for_fraud(G)

    table = Table(title="Flagged High-Risk UPI Accounts (Graph Anomaly Engine)")
    table.add_column("Rank", justify="center", style="bold white")
    table.add_column("Flagged UPI ID", style="bold red")
    table.add_column("Risk Score", justify="right", style="bold yellow")
    table.add_column("Triggered Graph Topology Rules", style="cyan")

    for idx, item in enumerate(flagged[:15], start=1):
        table.add_row(str(idx), item["upi_id"], f"{item['risk_score']}/100", item["reasons"])

    console.print(table)

@app.command()
def investigate(upi_id: str):
    """Step 3: Extract 2-hop subgraph and generate Explainable GraphRAG SAR Report."""
    G = build_knowledge_graph()
    context_md = get_subgraph_context(G, upi_id)
    console.print(Panel(Markdown(context_md), title=f"[bold yellow]Extracted 2-Hop Graph Topology: {upi_id}[/bold yellow]", border_style="yellow"))

    console.print("[bold magenta]Synthesizing Explainable Forensic SAR via GraphRAG Copilot...[/bold magenta]")
    report = generate_forensic_report(context_md, upi_id)
    console.print(Panel(Markdown(report), title="[bold green]Automated Suspicious Activity Report (SAR)[/bold green]", border_style="green"))

if __name__ == "__main__":
    app()