"""
context_graph_engine.py
─────────────────────────────────────────────────────────────────────────────
Context Graph Engine — Advertising Edition
Transforms raw brand data into a structured knowledge graph and generates
coherent, traceable prompts for AI content generation.

DEMO MODE (default): Uses pre-generated mock responses. No API key needed.
LIVE MODE: Set USE_LIVE_AI = True and add your API key to run with real AI.

─────────────────────────────────────────────────────────────────────────────
TO RUN WITH REAL AI (local):
1. pip install streamlit anthropic pyvis
2. Set your API key:
   export ANTHROPIC_API_KEY="sk-ant-..."
   OR create a .env file with ANTHROPIC_API_KEY=sk-ant-...
3. Set USE_LIVE_AI = True below
4. streamlit run context_graph_engine.py
─────────────────────────────────────────────────────────────────────────────
"""

import streamlit as st
import json
import os
import re
import time
from typing import Optional

# ── Configuration ─────────────────────────────────────────────────────────────
USE_LIVE_AI = False  # Set to True + add API key to enable real AI

# To use live AI, either:
# Option A: Set environment variable ANTHROPIC_API_KEY
# Option B: Uncomment and fill the line below
# os.environ["ANTHROPIC_API_KEY"] = "sk-ant-your-key-here"

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Context Graph Engine",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Styling ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Mono:wght@300;400;500&family=DM+Sans:wght@300;400;500&display=swap');

:root {
    --ink:     #0D0D0D;
    --paper:   #F5F0E8;
    --cream:   #EDE8DC;
    --accent:  #C4621A;
    --accent2: #1A4D6B;
    --muted:   #8A8070;
    --node-brand:    #C4621A;
    --node-audience: #1A4D6B;
    --node-value:    #2E7D4F;
    --node-tone:     #7B3FA0;
    --node-restrict: #B03A2E;
    --node-example:  #8A6914;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: var(--paper);
    color: var(--ink);
}

.stApp { background-color: var(--paper); }

h1, h2, h3 { font-family: 'DM Serif Display', serif; }

.main-title {
    font-family: 'DM Serif Display', serif;
    font-size: 3.2rem;
    letter-spacing: -0.02em;
    line-height: 1.1;
    color: var(--ink);
    margin-bottom: 0.2rem;
}

.main-subtitle {
    font-family: 'DM Mono', monospace;
    font-size: 0.85rem;
    color: var(--muted);
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 2rem;
}

.step-badge {
    display: inline-block;
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--accent);
    border: 1px solid var(--accent);
    padding: 0.2rem 0.6rem;
    border-radius: 2px;
    margin-bottom: 0.5rem;
}

.section-title {
    font-family: 'DM Serif Display', serif;
    font-size: 1.6rem;
    color: var(--ink);
    margin-bottom: 0.3rem;
}

.section-desc {
    font-family: 'DM Sans', sans-serif;
    font-size: 0.9rem;
    color: var(--muted);
    margin-bottom: 1.5rem;
    line-height: 1.6;
}

.node-card {
    background: white;
    border-left: 3px solid var(--accent);
    padding: 0.8rem 1rem;
    margin-bottom: 0.6rem;
    border-radius: 0 4px 4px 0;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}

.node-card.audience { border-left-color: var(--node-audience); }
.node-card.value    { border-left-color: var(--node-value); }
.node-card.tone     { border-left-color: var(--node-tone); }
.node-card.restrict { border-left-color: var(--node-restrict); }
.node-card.example  { border-left-color: var(--node-example); }

.node-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--muted);
    margin-bottom: 0.2rem;
}

.node-value-text {
    font-family: 'DM Sans', sans-serif;
    font-size: 0.9rem;
    color: var(--ink);
    font-weight: 500;
}

.edge-item {
    font-family: 'DM Mono', monospace;
    font-size: 0.8rem;
    color: var(--muted);
    padding: 0.3rem 0;
    border-bottom: 1px solid var(--cream);
}

.edge-item:last-child { border-bottom: none; }

.prompt-box {
    background: var(--ink);
    color: #F5F0E8;
    font-family: 'DM Mono', monospace;
    font-size: 0.85rem;
    line-height: 1.8;
    padding: 2rem;
    border-radius: 4px;
    white-space: pre-wrap;
    position: relative;
}

.prompt-section-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: var(--accent);
    margin-top: 1rem;
    margin-bottom: 0.3rem;
}

.trace-tag {
    display: inline-block;
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    background: rgba(196,98,26,0.15);
    color: var(--accent);
    padding: 0.1rem 0.4rem;
    border-radius: 2px;
    margin: 0.1rem;
}

.demo-banner {
    background: var(--cream);
    border: 1px solid #D4C9B0;
    border-radius: 4px;
    padding: 0.6rem 1rem;
    font-family: 'DM Mono', monospace;
    font-size: 0.75rem;
    color: var(--muted);
    margin-bottom: 1.5rem;
}

.stats-row {
    display: flex;
    gap: 1.5rem;
    margin: 1rem 0;
}

.stat-item {
    text-align: center;
}

.stat-number {
    font-family: 'DM Serif Display', serif;
    font-size: 2rem;
    color: var(--accent);
    line-height: 1;
}

.stat-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--muted);
}

.divider {
    border: none;
    border-top: 1px solid #D4C9B0;
    margin: 2rem 0;
}

textarea { font-family: 'DM Mono', monospace !important; font-size: 0.85rem !important; }

.stButton > button {
    background-color: var(--ink) !important;
    color: var(--paper) !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.8rem !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    border: none !important;
    border-radius: 2px !important;
    padding: 0.6rem 1.8rem !important;
    transition: background 0.2s !important;
}

.stButton > button:hover {
    background-color: var(--accent) !important;
}

.stSelectbox label, .stTextArea label {
    font-family: 'DM Mono', monospace !important;
    font-size: 0.75rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
    color: var(--muted) !important;
}

[data-testid="stSidebar"] { background: var(--cream); }
</style>
""", unsafe_allow_html=True)


# ── Mock Data ─────────────────────────────────────────────────────────────────
MOCK_GRAPH = {
    "brand": {
        "name": "Volta Energy Drinks",
        "description": "Premium functional energy drink targeting urban creatives",
        "industry": "FMCG / Beverage"
    },
    "nodes": [
        {"id": "brand_core",   "type": "brand",    "label": "Volta",              "detail": "Premium functional energy for urban creatives"},
        {"id": "aud_primary",  "type": "audience", "label": "Urban Creatives",    "detail": "25–35, designers, artists, freelancers in major cities"},
        {"id": "aud_secondary","type": "audience", "label": "Late-Night Workers", "detail": "Tech workers, startup founders, night-shift professionals"},
        {"id": "val_01",       "type": "value",    "label": "Authenticity",       "detail": "Real ingredients, no artificial posturing"},
        {"id": "val_02",       "type": "value",    "label": "Performance",        "detail": "Functional, science-backed energy — not hype"},
        {"id": "val_03",       "type": "value",    "label": "Urban Edge",         "detail": "Street-level, culturally aware, anti-corporate"},
        {"id": "tone_01",      "type": "tone",     "label": "Direct",             "detail": "No fluff. Gets to the point."},
        {"id": "tone_02",      "type": "tone",     "label": "Dry Wit",            "detail": "Smart humor, never silly or forced"},
        {"id": "tone_03",      "type": "tone",     "label": "Confident",          "detail": "Declarative statements, no hedging"},
        {"id": "restrict_01",  "type": "restrict", "label": "No health claims",   "detail": "Avoid medical/clinical language per regulation"},
        {"id": "restrict_02",  "type": "restrict", "label": "No toxic hustle",    "detail": "Brand avoids glorifying overwork or burnout culture"},
        {"id": "example_01",   "type": "example",  "label": "Tagline ref",        "detail": "\"Made for the ones who make things.\""},
        {"id": "example_02",   "type": "example",  "label": "Tone ref",           "detail": "\"You don't need more caffeine. You need better caffeine.\""},
    ],
    "edges": [
        {"from": "brand_core",   "to": "aud_primary",  "relation": "targets"},
        {"from": "brand_core",   "to": "aud_secondary","relation": "reaches"},
        {"from": "brand_core",   "to": "val_01",       "relation": "embodies"},
        {"from": "brand_core",   "to": "val_02",       "relation": "embodies"},
        {"from": "brand_core",   "to": "val_03",       "relation": "embodies"},
        {"from": "val_01",       "to": "tone_01",      "relation": "shapes"},
        {"from": "val_03",       "to": "tone_02",      "relation": "shapes"},
        {"from": "val_02",       "to": "tone_03",      "relation": "shapes"},
        {"from": "aud_primary",  "to": "restrict_02",  "relation": "constrains"},
        {"from": "brand_core",   "to": "restrict_01",  "relation": "constrained_by"},
        {"from": "tone_01",      "to": "example_02",   "relation": "exemplified_by"},
        {"from": "val_01",       "to": "example_01",   "relation": "exemplified_by"},
    ]
}

MOCK_PROMPTS = {
    "Social media post (Instagram)": """[SYSTEM — BRAND CONTEXT]
You are a copywriter for Volta Energy Drinks.
Brand position: Premium functional energy for urban creatives.
Industry: FMCG / Beverage

[AUDIENCE CONTEXT]
Primary: Urban Creatives — designers, artists, freelancers (25–35, major cities)
Secondary: Late-Night Workers — tech workers, startup founders

[BRAND VALUES — ordered by priority]
1. Authenticity → Real ingredients, no artificial posturing
2. Performance → Functional, science-backed energy — not hype
3. Urban Edge → Street-level, culturally aware, anti-corporate

[VOICE & TONE]
- Direct: No fluff. Gets to the point.
- Dry Wit: Smart humor, never silly or forced
- Confident: Declarative statements, no hedging

[CONSTRAINTS — non-negotiable]
✗ No health claims or medical/clinical language
✗ No toxic hustle glorification — avoid overwork/burnout framing

[REFERENCE EXAMPLES]
Tagline: "Made for the ones who make things."
Tone ref: "You don't need more caffeine. You need better caffeine."

[TASK]
Write 3 Instagram captions for a product launch post.
Format: caption + 5 hashtags. Max 150 characters per caption.
Tone must reflect: Direct + Dry Wit. Do not use exclamation marks.""",

    "Email campaign": """[SYSTEM — BRAND CONTEXT]
You are a copywriter for Volta Energy Drinks.
Brand position: Premium functional energy for urban creatives.
Industry: FMCG / Beverage

[AUDIENCE CONTEXT]
Primary: Urban Creatives — designers, artists, freelancers (25–35, major cities)
Email list: opted-in customers, existing brand awareness assumed

[BRAND VALUES — ordered by priority]
1. Authenticity → Real ingredients, no artificial posturing
2. Performance → Functional, science-backed energy — not hype
3. Urban Edge → Street-level, culturally aware, anti-corporate

[VOICE & TONE]
- Direct: No fluff. Gets to the point.
- Confident: Declarative statements, no hedging
- Dry Wit: Smart humor, never silly or forced

[CONSTRAINTS — non-negotiable]
✗ No health claims or medical/clinical language
✗ No toxic hustle glorification
✗ No corporate email clichés ("exciting news", "we're thrilled")

[REFERENCE EXAMPLES]
Tone ref: "You don't need more caffeine. You need better caffeine."

[TASK]
Write a product launch email.
Structure: Subject line + Preview text + Body (3 paragraphs max) + CTA
Audience already knows the brand. Skip the introduction.""",

    "Out-of-home / billboard": """[SYSTEM — BRAND CONTEXT]
You are a copywriter for Volta Energy Drinks.
Brand position: Premium functional energy for urban creatives.
Industry: FMCG / Beverage

[AUDIENCE CONTEXT]
Urban commuters, street-level exposure, 3-second read time maximum

[BRAND VALUES — ordered by priority]
1. Urban Edge → Street-level, culturally aware, anti-corporate
2. Authenticity → Real ingredients, no artificial posturing
3. Performance → Functional, science-backed energy — not hype

[VOICE & TONE]
- Direct: Maximum impact per word
- Confident: One declarative idea per execution
- No questions, no soft language

[CONSTRAINTS — non-negotiable]
✗ No health claims
✗ No more than 7 words per headline
✗ No tagline repetition from existing campaign

[REFERENCE EXAMPLES]
Existing tagline (do not repeat): "Made for the ones who make things."

[TASK]
Write 5 billboard headline options.
Each: max 7 words. No punctuation except periods.
Rank them by urban relevance.""",

    "Brand voice guidelines": """[SYSTEM — BRAND CONTEXT]
You are a brand strategist documenting Volta Energy Drinks.
Brand position: Premium functional energy for urban creatives.
Industry: FMCG / Beverage

[FULL BRAND GRAPH]
Values: Authenticity, Performance, Urban Edge
Tone: Direct, Dry Wit, Confident
Audience: Urban Creatives (primary), Late-Night Workers (secondary)
Constraints: No health claims, No toxic hustle framing
Reference language: "Made for the ones who make things." / "You don't need more caffeine. You need better caffeine."

[TASK]
Write a brand voice guidelines document.
Structure:
1. Voice in one sentence
2. The three tone pillars with DO/DON'T examples (2 each)
3. Words we own / Words we avoid
4. One paragraph on what makes Volta's voice distinct from competitors

Format for internal creative team use."""
}

MOCK_RAW_INPUT = """Brand: Volta Energy Drinks
A premium functional energy drink for urban creatives who need sustained focus, not a sugar crash.

Our audience:
- Primary: Designers, illustrators, creative directors, freelancers. 25-35, living in Buenos Aires, São Paulo, Mexico City, Miami. They value craft and hate corporate BS.
- Secondary: Startup founders, tech workers, night-shift creatives who work unconventional hours.

What we stand for:
- Real ingredients, transparent formulation. We don't hide behind "proprietary blends."
- Performance that's functional and science-backed. Not hype, not vibes.
- Urban culture. We're street-level, not aspirational luxury.

How we talk:
- Direct. We don't waste words.
- Smart humor. Dry, never silly. Never forced.
- Confident. We make statements. We don't ask questions.

What we never do:
- No health claims. No "boosts your immune system" nonsense.
- We don't glorify hustle culture or burnout. Our audience is already aware of that trap.

Examples of our voice:
- "Made for the ones who make things."
- "You don't need more caffeine. You need better caffeine."
- "No shortcuts. No shortcuts."
"""


# ── AI Integration ─────────────────────────────────────────────────────────────
def extract_graph_with_ai(raw_text: str) -> dict:
    """
    LIVE MODE: Calls Anthropic API to extract a knowledge graph from raw brand text.
    Returns structured JSON matching the graph schema.

    To enable: set USE_LIVE_AI = True and provide ANTHROPIC_API_KEY.
    """
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

        system_prompt = """You are a brand knowledge graph extractor.
Given raw brand input text, extract a structured knowledge graph in JSON format.

Return ONLY valid JSON with this exact structure:
{
  "brand": {"name": "...", "description": "...", "industry": "..."},
  "nodes": [
    {"id": "unique_id", "type": "brand|audience|value|tone|restrict|example", "label": "short label", "detail": "longer description"}
  ],
  "edges": [
    {"from": "node_id", "to": "node_id", "relation": "targets|embodies|shapes|constrains|constrained_by|exemplified_by|reaches"}
  ]
}

Node type rules:
- brand: the core brand identity (1 node)
- audience: target audience segments
- value: brand values and principles
- tone: voice and tone attributes
- restrict: things the brand must NOT do
- example: reference copy or tagline examples

Create meaningful edges between related nodes."""

        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=2000,
            system=system_prompt,
            messages=[{"role": "user", "content": f"Extract the knowledge graph from this brand input:\n\n{raw_text}"}]
        )

        text = response.content[0].text
        clean = re.sub(r'```json|```', '', text).strip()
        return json.loads(clean)

    except Exception as e:
        st.error(f"AI extraction failed: {e}. Falling back to demo data.")
        return MOCK_GRAPH


def generate_prompt_with_ai(graph: dict, use_case: str) -> str:
    """
    LIVE MODE: Calls Anthropic API to generate a structured prompt from the knowledge graph.

    To enable: set USE_LIVE_AI = True and provide ANTHROPIC_API_KEY.
    """
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

        graph_summary = json.dumps(graph, indent=2)

        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=1500,
            messages=[{
                "role": "user",
                "content": f"""Given this brand knowledge graph:

{graph_summary}

Generate a structured, traceable system prompt for the following use case:
USE CASE: {use_case}

The prompt must:
1. Use [SECTION HEADERS] in brackets
2. Include all relevant nodes from the graph
3. Order values by priority (most defining first)
4. List constraints as non-negotiable with ✗ prefix
5. Include reference examples as-is
6. End with a clear [TASK] section specific to the use case

Format as plain text, not markdown."""
            }]
        )
        return response.content[0].text

    except Exception as e:
        st.error(f"Prompt generation failed: {e}. Falling back to demo data.")
        return MOCK_PROMPTS.get(use_case, MOCK_PROMPTS["Social media post (Instagram)"])


# ── Graph Renderer ─────────────────────────────────────────────────────────────
def render_graph_visual(graph: dict):
    """Renders the knowledge graph as an interactive HTML visualization."""

    NODE_COLORS = {
        "brand":    "#C4621A",
        "audience": "#1A4D6B",
        "value":    "#2E7D4F",
        "tone":     "#7B3FA0",
        "restrict": "#B03A2E",
        "example":  "#8A6914",
    }

    NODE_SIZES = {
        "brand": 40, "audience": 30, "value": 28,
        "tone": 24, "restrict": 22, "example": 20,
    }

    nodes_js = []
    for n in graph["nodes"]:
        color = NODE_COLORS.get(n["type"], "#666")
        size  = NODE_SIZES.get(n["type"], 20)
        nodes_js.append(f"""{{
            id: '{n["id"]}',
            label: '{n["label"]}',
            title: '{n["detail"]}',
            color: {{ background: '{color}', border: '{color}', highlight: {{ background: '{color}', border: '#fff' }} }},
            font: {{ color: '#F5F0E8', size: 13, face: 'DM Sans' }},
            size: {size},
            shape: 'dot'
        }}""")

    edges_js = []
    for i, e in enumerate(graph["edges"]):
        edges_js.append(f"""{{
            id: {i},
            from: '{e["from"]}',
            to: '{e["to"]}',
            label: '{e["relation"]}',
            font: {{ size: 9, color: '#8A8070', face: 'DM Mono' }},
            color: {{ color: '#D4C9B0', highlight: '#C4621A' }},
            arrows: 'to',
            smooth: {{ type: 'curvedCW', roundness: 0.2 }}
        }}""")

    html = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<script src="https://cdnjs.cloudflare.com/ajax/libs/vis/4.21.0/vis.min.js"></script>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/vis/4.21.0/vis.min.css">
<style>
  body {{ margin: 0; background: #0D0D0D; }}
  #graph {{ width: 100%; height: 480px; }}
</style>
</head>
<body>
<div id="graph"></div>
<script>
var nodes = new vis.DataSet([{','.join(nodes_js)}]);
var edges = new vis.DataSet([{','.join(edges_js)}]);
var container = document.getElementById('graph');
var options = {{
    physics: {{
        enabled: true,
        barnesHut: {{ gravitationalConstant: -3000, springLength: 130, springConstant: 0.04 }},
        stabilization: {{ iterations: 150 }}
    }},
    interaction: {{ hover: true, tooltipDelay: 100 }},
    edges: {{ width: 1.5 }},
}};
var network = new vis.Network(container, {{ nodes: nodes, edges: edges }}, options);
</script>
</body>
</html>
"""
    return html


# ── Helpers ───────────────────────────────────────────────────────────────────
def get_nodes_by_type(graph: dict, ntype: str):
    return [n for n in graph["nodes"] if n["type"] == ntype]

def count_graph(graph: dict):
    return len(graph["nodes"]), len(graph["edges"])

def simulate_processing():
    steps = [
        "Tokenizing raw input...",
        "Identifying entity candidates...",
        "Classifying node types...",
        "Inferring relational edges...",
        "Validating graph coherence...",
        "Context graph ready ✓"
    ]
    placeholder = st.empty()
    for step in steps:
        placeholder.markdown(f'<p style="font-family:\'DM Mono\',monospace;font-size:0.8rem;color:#8A8070;">⬡ {step}</p>', unsafe_allow_html=True)
        time.sleep(0.3)
    placeholder.empty()


# ── App Layout ────────────────────────────────────────────────────────────────
def main():

    # Header
    st.markdown('<h1 class="main-title">Context Graph Engine</h1>', unsafe_allow_html=True)
    st.markdown('<p class="main-subtitle">⬡ Advertising Edition · Knowledge Graph → Prompt Architecture</p>', unsafe_allow_html=True)

    if not USE_LIVE_AI:
        st.markdown("""
<div class="demo-banner">
⬡ DEMO MODE — Running with pre-generated data.
To use live AI: set USE_LIVE_AI = True and add your ANTHROPIC_API_KEY to the environment.
See instructions at the top of context_graph_engine.py
</div>
""", unsafe_allow_html=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # ── STEP 1: INPUT ──────────────────────────────────────────────────────────
    st.markdown('<div class="step-badge">Step 01</div>', unsafe_allow_html=True)
    st.markdown('<h2 class="section-title">Raw Brand Input</h2>', unsafe_allow_html=True)
    st.markdown('<p class="section-desc">Paste any unstructured brand data: briefs, guidelines, positioning docs, tone examples. The engine handles the mess.</p>', unsafe_allow_html=True)

    col_input, col_meta = st.columns([3, 1])

    with col_input:
        raw_input = st.text_area(
            "Raw brand data",
            value=MOCK_RAW_INPUT,
            height=280,
            label_visibility="collapsed",
            placeholder="Paste brand brief, guidelines, tone examples, positioning docs..."
        )

    with col_meta:
        st.markdown("""
<div style="background:white;padding:1.2rem;border-radius:4px;height:100%;">
<p style="font-family:'DM Mono',monospace;font-size:0.65rem;text-transform:uppercase;letter-spacing:0.1em;color:#8A8070;margin-bottom:0.8rem;">What to include</p>
<p style="font-size:0.82rem;color:#0D0D0D;line-height:1.7;margin:0;">
✓ Brand name & positioning<br>
✓ Target audiences<br>
✓ Core values<br>
✓ Voice & tone descriptors<br>
✓ What the brand avoids<br>
✓ Copy examples & references
</p>
</div>
""", unsafe_allow_html=True)

    use_case = st.selectbox(
        "Content use case",
        options=list(MOCK_PROMPTS.keys()),
        index=0,
    )

    run_btn = st.button("⬡ Build Context Graph")

    if run_btn or st.session_state.get("graph_built"):

        if run_btn:
            st.session_state["graph_built"] = True
            with st.spinner(""):
                simulate_processing()

                if USE_LIVE_AI:
                    graph = extract_graph_with_ai(raw_input)
                    prompt = generate_prompt_with_ai(graph, use_case)
                else:
                    graph  = MOCK_GRAPH
                    prompt = MOCK_PROMPTS.get(use_case, MOCK_PROMPTS["Social media post (Instagram)"])

                st.session_state["graph"]  = graph
                st.session_state["prompt"] = prompt
                st.session_state["use_case"] = use_case

        graph  = st.session_state.get("graph",  MOCK_GRAPH)
        prompt = st.session_state.get("prompt", MOCK_PROMPTS["Social media post (Instagram)"])

        st.markdown('<hr class="divider">', unsafe_allow_html=True)

        # ── STEP 2: GRAPH ──────────────────────────────────────────────────────
        st.markdown('<div class="step-badge">Step 02</div>', unsafe_allow_html=True)
        st.markdown('<h2 class="section-title">Knowledge Graph</h2>', unsafe_allow_html=True)
        st.markdown('<p class="section-desc">Raw input structured as a network of entities and relationships. Each node becomes a traceable element in the final prompt.</p>', unsafe_allow_html=True)

        n_nodes, n_edges = count_graph(graph)

        col_stats = st.columns(5)
        type_counts = {}
        for n in graph["nodes"]:
            type_counts[n["type"]] = type_counts.get(n["type"], 0) + 1

        labels = ["nodes", "edges", "audiences", "values", "tone attrs"]
        values = [n_nodes, n_edges,
                  type_counts.get("audience", 0),
                  type_counts.get("value", 0),
                  type_counts.get("tone", 0)]

        for col, lbl, val in zip(col_stats, labels, values):
            with col:
                st.markdown(f'<div class="stat-item"><div class="stat-number">{val}</div><div class="stat-label">{lbl}</div></div>', unsafe_allow_html=True)

        # Graph visualization
        graph_html = render_graph_visual(graph)
        st.components.v1.html(graph_html, height=500)

        # Node breakdown
        st.markdown("#### Graph Nodes")
        col_left, col_right = st.columns(2)

        node_types_left  = ["brand", "audience", "value"]
        node_types_right = ["tone", "restrict", "example"]

        type_labels = {
            "brand": "Brand Core", "audience": "Audience",
            "value": "Values", "tone": "Tone",
            "restrict": "Restrictions", "example": "Examples"
        }

        for col, types in [(col_left, node_types_left), (col_right, node_types_right)]:
            with col:
                for ntype in types:
                    nodes = get_nodes_by_type(graph, ntype)
                    if nodes:
                        st.markdown(f'<p class="prompt-section-label">{type_labels[ntype]}</p>', unsafe_allow_html=True)
                        for n in nodes:
                            st.markdown(f'<div class="node-card {ntype}"><div class="node-label">{n["id"]}</div><div class="node-value-text">{n["label"]}</div><div style="font-size:0.8rem;color:#8A8070;margin-top:0.2rem;">{n["detail"]}</div></div>', unsafe_allow_html=True)

        # Edges
        with st.expander("View relational edges"):
            for e in graph["edges"]:
                from_node = next((n for n in graph["nodes"] if n["id"] == e["from"]), {})
                to_node   = next((n for n in graph["nodes"] if n["id"] == e["to"]),   {})
                st.markdown(f'<div class="edge-item">[ {from_node.get("label","?")} ] —— {e["relation"]} ——→ [ {to_node.get("label","?")} ]</div>', unsafe_allow_html=True)

        st.markdown('<hr class="divider">', unsafe_allow_html=True)

        # ── STEP 3: PROMPT ─────────────────────────────────────────────────────
        st.markdown('<div class="step-badge">Step 03</div>', unsafe_allow_html=True)
        st.markdown(f'<h2 class="section-title">Generated Prompt</h2>', unsafe_allow_html=True)
        st.markdown(f'<p class="section-desc">Structured system prompt for: <strong>{st.session_state.get("use_case", use_case)}</strong>. Every section is traceable to a node in the graph above.</p>', unsafe_allow_html=True)

        # Traceability tags
        st.markdown("**Graph → Prompt traceability**")
        trace_cols = st.columns(6)
        trace_items = [
            ("brand", "#C4621A", "Brand"),
            ("audience", "#1A4D6B", "Audience"),
            ("value", "#2E7D4F", "Values"),
            ("tone", "#7B3FA0", "Tone"),
            ("restrict", "#B03A2E", "Constraints"),
            ("example", "#8A6914", "Examples"),
        ]
        for col, (ntype, color, label) in zip(trace_cols, trace_items):
            count = type_counts.get(ntype, 0)
            with col:
                st.markdown(f'<div style="text-align:center;"><div style="width:12px;height:12px;border-radius:50%;background:{color};display:inline-block;margin-right:4px;"></div><span style="font-family:\'DM Mono\',monospace;font-size:0.7rem;color:#8A8070;">{label} ({count})</span></div>', unsafe_allow_html=True)

        # Prompt display
        st.markdown(f'<div class="prompt-box">{prompt}</div>', unsafe_allow_html=True)

        # Copy button
        st.code(prompt, language=None)

        st.markdown('<hr class="divider">', unsafe_allow_html=True)

        # ── FOOTER ─────────────────────────────────────────────────────────────
        st.markdown("""
<div style="text-align:center;padding:1rem 0 2rem;">
<p style="font-family:'DM Mono',monospace;font-size:0.7rem;color:#8A8070;letter-spacing:0.08em;">
CONTEXT GRAPH ENGINE · ADVERTISING EDITION<br>
Built by <a href="https://www.linkedin.com/in/indiravalentinarequiz/" style="color:#C4621A;text-decoration:none;">R. Indira Valentina Réquiz</a> ·
<a href="https://rainvare.github.io/portfolio/" style="color:#C4621A;text-decoration:none;">Portfolio</a>
</p>
</div>
""", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
