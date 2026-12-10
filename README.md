# GraphRAG Financial Fraud Investigation Copilot

![Status](https://img.shields.io/badge/Status-Enterprise--Ready-brightgreen)
![Language](https://img.shields.io/badge/Language-Python-blue)
![Graph](https://img.shields.io/badge/Engine-NetworkX-orange)

## 🕵️‍♂️ Overview
The **GraphRAG Fraud Copilot** is an enterprise-grade financial forensic platform. Unlike traditional fraud detection systems that analyze transactions in isolation, this system builds a **Knowledge Graph** to map complex relationships between UPI accounts, physical devices (IMEIs), and telecommunication data.

By utilizing **GraphRAG (Retrieval-Augmented Generation over Graphs)**, the Copilot automatically detects sophisticated fraud patterns like **Money Laundering Loops**, **Smurfing Rings**, and **Collusive Hardware Hijacking**, synthesizing the evidence into professional, AI-generated Suspicious Activity Reports (SAR).

---

## 🚀 Key Features
*   **Multi-Hop Topology Mapping**: Visualizes hidden money trails 2 hops deep to uncover syndicate connections.
*   **Graph Anomaly Engine**: Detects circular laundering, high-velocity smurfing, and shared-device collusion without heavy SciPy dependencies.
*   **Forensic AI Copilot**: Uses context-aware LLM analysis to turn raw graph data into actionable compliance documents.
*   **Modern 2026 Enterprise UI**: Cyber-secure dark-mode dashboard featuring an interactive force-directed network graph and one-click reporting.

---

## 🛠 Tech Stack
*   **Backend**: Python, FastAPI, NetworkX (Graph Analytics)
*   **Frontend**: Tailwind CSS, Vis-Network, JavaScript (Fetch API)
*   **AI/LLM**: GraphRAG orchestration with customizable system prompts
*   **Interface**: FastAPI-served modern web UI (Unified full-stack architecture)

---

## 📦 Getting Started

### 1. Prerequisites
Ensure you have Python 3.14+ and Node.js installed.

### 2. Setup
```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/fraud-copilot.git
cd fraud-copilot

# Install dependencies
pip install -r requirements.txt
```

### 3. Launching the System
You can run the entire platform as a single unified service:

```bash
# Set Python path
$env:PYTHONPATH = $PWD

# Start the unified API/UI server
python -m uvicorn backend.main:app --port 8000 --host 127.0.0.1
```

**Access the Dashboard at:** `http://localhost:8000`

---

## 🔍 Fraud Patterns Detected
| Pattern | Detection Logic |
| :--- | :--- |
| **Money Laundering Loop** | Strongly Connected Components analysis (Size > 1). |
| **Smurfing Fan-In** | High-velocity edge aggregation (Fan-in > 8, rapid time-window). |
| **Shared Hardware Ring** | Multi-account multiplexing on identical IMEI IDs. |

---

## 🤖 AI Forensic SAR Reporting
The Copilot generates a 3-part investigative report for any target VPA:
1. **Executive Risk Verdict**: High/Critical alert status.
2. **Topology Evidence**: Chronological breakdown of money flows.
3. **Compliance Action**: Targeted freeze/blacklist recommendations.

---

<p align="center"><i>🤖 Generated with <a href="https://claude.com/claude-code">Claude Code</a></i></p>
Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
