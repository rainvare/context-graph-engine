# Context Graph Engine — Advertising Edition

## The Problem

AI content generation for advertising fails in a predictable way: the output sounds generic because the context was generic. Most teams paste a one-paragraph brand brief into a prompt and wonder why the copy doesn't sound like the brand.

The actual problem isn't the model — it's the context architecture. Brand knowledge exists as unstructured text scattered across briefs, guidelines, and institutional memory. Without structure, the model can't reason about priorities, relationships, or constraints. It just pattern-matches to "advertising tone."

## What This Does

Context Graph Engine takes raw, unstructured brand input — a brief, a set of guidelines, tone examples, whatever the team has — and transforms it into a structured knowledge graph. From that graph, it generates a coherent, traceable system prompt where every section can be traced back to a specific node.

**The key insight:** the graph is the intermediate layer that makes the prompt defensible. You're not just writing instructions — you're encoding a brand ontology that the model can reason against.

**Three-step flow:**

1. **Input** — paste any unstructured brand data: positioning docs, tone guides, copy examples, restrictions
2. **Graph** — the engine extracts entities (brand, audiences, values, tone, restrictions, examples) and maps their relationships
3. **Prompt** — generates a structured system prompt for a specific use case, with full traceability from graph nodes to prompt sections

---

## Architecture

```
raw_input (unstructured text)
        │
        ▼
[Extraction Layer]
  → Entity classification (brand / audience / value / tone / restrict / example)
  → Relation inference (targets / embodies / shapes / constrains / exemplified_by)
        │
        ▼
[Knowledge Graph]
  → Nodes: typed entities with labels and details
  → Edges: directed relationships between nodes
  → Visual: interactive network (vis.js)
        │
        ▼
[Prompt Generator]
  → Ordered by node priority (brand → audience → values → tone → constraints → examples)
  → Sectioned with traceable headers
  → Use-case specific task instruction
```

### Node Types

| Type | Description | Example |
|------|-------------|---------|
| `brand` | Core brand identity | "Volta — premium functional energy" |
| `audience` | Target segments | "Urban Creatives, 25–35" |
| `value` | Brand principles | "Authenticity", "Performance" |
| `tone` | Voice attributes | "Direct", "Dry Wit" |
| `restrict` | Non-negotiable constraints | "No health claims" |
| `example` | Reference copy | "Made for the ones who make things." |

### Edge Relations

`targets` · `reaches` · `embodies` · `shapes` · `constrains` · `constrained_by` · `exemplified_by`

---

## Running the App

### Demo Mode (no API key needed)

```bash
pip install streamlit
streamlit run context_graph_engine.py
```

Runs with pre-generated mock data for a fictional energy drink brand (Volta).

### Live Mode (real AI extraction)

```bash
pip install streamlit anthropic
export ANTHROPIC_API_KEY="sk-ant-your-key-here"
```

Then in `context_graph_engine.py`, set:
```python
USE_LIVE_AI = True
```

```bash
streamlit run context_graph_engine.py
```

In live mode, the engine uses Claude to:
1. Extract the knowledge graph from your raw brand input
2. Generate the structured prompt from the graph

---

## Supported Use Cases

- Social media post (Instagram)
- Email campaign
- Out-of-home / billboard
- Brand voice guidelines

Extend by adding entries to `MOCK_PROMPTS` (demo) or the prompt generator handles any use case in live mode.

---

## Theoretical Framework

This project applies concepts from context engineering research to the advertising domain:

- **Context as structured data, not text**: Following the C = A(c₁, c₂, ..., cₙ) model where instructions, knowledge, and constraints are discrete, addressable components
- **Graph-based knowledge representation**: Knowledge Agentic Graph (KAG) approach — using typed nodes and directed edges instead of flat text to enable relational reasoning
- **Prompt traceability**: Every section of the output prompt maps to a specific graph node, making the context auditable and editable at the component level
- **Context pathology prevention**: The graph structure prevents the "context distraction" problem where conflicting or unweighted information degrades model output

---

## Tech Stack

`Python 3` · `Streamlit` · `vis.js` · `Anthropic Claude API` (optional)

---

*Built by [R. Indira Valentina Réquiz](https://www.linkedin.com/in/indiravalentinarequiz/) · [Portfolio](https://rainvare.github.io/portfolio/)*
