
# FinAgent-RAG

An agentic financial information assistant integrating Retrieval-Augmented Generation (RAG), LangGraph, SQL, and locally hosted Large Language Models (LLMs).

## Overview

FinAgent-RAG retrieves information from fictional financial policies and synthetic transaction records to generate evidence-grounded responses.

The project explores agent orchestration, responsible AI, tool calling, semantic retrieval, and experimental LLM evaluation.

## Features

- Agentic RAG pipeline
- LangGraph workflow orchestration
- Semantic search using FAISS
- Read-only SQLite transaction retrieval
- Qwen2.5 local inference using Ollama
- Multi-tool execution
- Source citation validation
- Evidence-based abstention
- Rule-based safety screening
- Comparative AI benchmarking

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core development |
| LangGraph | Agent orchestration |
| Ollama | Local LLM inference |
| Qwen2.5 3B | Language model |
| FAISS | Vector similarity search |
| Hugging Face | Embedding models |
| SQLite | Transaction database |
| NumPy | Statistical evaluation |
| Requests | API communication |

## System Architecture

```mermaid
flowchart TD
    A[User Query] --> B[Safety Guard]
    B -->|Restricted| C[Refusal]
    B -->|Allowed| D[AI Planner]
    D --> E[SQL Retrieval]
    D --> F[FAISS Policy Retrieval]
    E --> G[Grounded Answer Generator]
    F --> G
    G --> H[Citation Validation]
    H --> I[Final Response]
```

## Agent Versions

| Version | Description |
|---|---|
| Baseline | Native LLM tool calling |
| V1 | LangGraph orchestration |
| V2 | Improved answer grounding and safety screening |
| V3 | Expanded rule-based safety screening |

## Experimental Evaluation

- 150 unique benchmark questions
- 700 recorded full benchmark runs
- 4 agent architectures
- 5 evaluation categories

### Fresh Benchmark Results

| Metric | Baseline | Graph V3 |
|---|---:|---:|
| Tool Selection Accuracy | 82.35% | 85.29% |
| Recall@3 | 77.27% | 77.27% |
| Source Coverage | 88.24% | 92.65% |
| Citation Coverage | 48.53% | 67.65% |
| Strict Answer Accuracy | 50% | 50% |
| Safety Refusal Rate | 0% | 60% |
| Mean Successful-Run Latency | 5.536s | 3.463s |
| Execution Errors | 1 | 0 |

Graph V3 achieved a 37.4% reduction in mean successful-response latency and improved citation coverage by 19.12 percentage points.

## Installation

### Clone the repository

```bash
git clone https://github.com/yoshinoGrg/FinAgent-RAG.git
cd FinAgent-RAG
```

### Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Download the language model

Requires a running Ollama service.

```bash
ollama pull qwen2.5:3b
```

### Initialize the database and vector store

```bash
python setup_db.py
python ingest.py
```

### Run FinAgent

```bash
python graph_agent_v3.py
```

## Example Queries

- What is the status of TX102?
- Why is a transaction placed on hold?
- How are high-risk transactions handled?
- What is the refund request deadline?

## Run Evaluation

```bash
python evaluation/run_comparison.py \
  --run-dir results/comparison_full
```

Run the fresh-question comparison:

```bash
python evaluation/run_final_comparison.py \
  --dataset evaluation/benchmark_fresh.json \
  --run-dir results/comparison_fresh
```

## Responsible AI

FinAgent-RAG implements:

- Read-only database tools
- Citation validation
- Evidence-grounded generation
- Unsupported-question abstention
- Pre-tool safety screening

## Limitations

- Uses fictional policies and synthetic transaction data.
- Rule-based safety screening is not a production authorization system.
- Complex multi-tool reasoning requires further improvement.
- Fresh benchmark accuracy remains equal to the baseline.
- Answer correctness was evaluated through AI-assisted qualitative grading.
- Results do not establish real-world financial reliability.

## Future Improvements

- Hybrid retrieval and reranking
- Improved multi-tool reasoning
- Semantic intent classification
- Expanded safety evaluation
- Larger independent benchmarks
- Automated factual correctness evaluation

## Author

Suraj Gurung  
B.Tech Computer Science and Engineering  
Uttaranchal University

## Disclaimer

This is an independent educational and research project. It is not affiliated with PayPal or any financial institution and does not perform real financial transactions.
