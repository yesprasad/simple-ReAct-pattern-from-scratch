# 🧠 ReAct Agent — Build Your Own AI Research Agent From Scratch

## 🚀 Overview

**ReAct Agent** is a minimal, from-scratch implementation of the **ReAct (Reason + Act)** framework — a prompting strategy that lets a language model interleave *thinking* and *acting* to solve problems that require real-world information.

This is **not** a LangChain wrapper. No agent framework. No abstraction layer hiding the mechanics.

🧩 **I have intentionally kept comments throughout the code to showcase the reasoning and intuition behind every architectural decision — from how message history acts as working memory, to why the LLM is stopped at `Observation:`, to how few-shot examples inside the tool descriptions improve tool-calling accuracy.**

This repo is for anyone who:
- Wants to **understand how AI agents actually work under the hood**
- Prefers **building and debugging their own loop** instead of trusting a black-box framework
- Aims to **demonstrate genuine understanding** of agent architecture — not just library usage

> 🧩 "I chose to build the ReAct loop, the tool registry, and the prompt structure entirely from scratch. Every line of code is there to help you see *why* agents behave the way they do — not just *that* they work."

---

## 🛠️ Key Features

- **ReAct Loop from Scratch**  
  Implements the full Thought → Action → Observation → Thought cycle described in the original [ReAct paper (2022)](https://arxiv.org/abs/2210.03629), with no framework in between.

- **Structured Prompt Design with Few-Shot Examples**  
  The system prompt gives the LLM an exact output format and a complete example of one ReAct cycle. This is deliberate — the quality of the prompt directly controls the reliability of structured output.

- **Message History as Working Memory**  
  The agent's context window *is* its memory. Each step appends the assistant's reasoning and the tool's observation to a growing message list, which is replayed on every LLM call.

- **Tool Registry Pattern**  
  Tools are registered as a simple `dict[str, callable]`. Adding a new tool never requires touching the agent loop — just add a function and register it.

- **Web Search via DuckDuckGo**  
  Uses `ddgs` to search the live web. Results include title, snippet, and source URL, formatted as readable text for the LLM to reason over.

- **Local LLM via Ollama**  
  Runs entirely offline using [Ollama](https://ollama.com/) — no API key, no cloud dependency. Configured with `qwen2.5:7b` but easy to swap.

- **Self-Correction on Bad Output**  
  When the LLM's response doesn't match the expected format, the agent feeds back a correction prompt and retries — instead of crashing.

- **Rich CLI Output**  
  Uses `rich` for colour-coded, panel-formatted terminal output. Each step — question, LLM response, tool call, and final answer — is visually distinct.

---

## 🧠 Architecture & Workflow

```
User Question
     │
     ▼
Build Messages (System Prompt + Question)
     │
     ▼
┌─────────────────────────────┐
│       ReAct Loop            │  ← max 6 steps
│                             │
│  1. Call LLM                │
│  2. Parse response          │
│     ├─ Thought + Action ──► Run Tool ──► Append Observation
│     ├─ Final Answer   ──► Print & Return
│     └─ Unknown format ──► Append Correction, Retry
└─────────────────────────────┘
```

```mermaid
flowchart TD
    A[User Question] --> B[Build Messages]
    B --> C[Call LLM via Ollama]
    C --> D{Parse Response}
    D -- Action --> E[Run Tool: web_search]
    E --> F[Append Observation to History]
    F --> C
    D -- Final Answer --> G[Print Answer & Return]
    D -- Unknown Format --> H[Append Correction Prompt]
    H --> C
```

---

## 📂 Project Structure

```
react-agent/
├── index.py               # Entry point — interactive CLI loop
├── agents/
│   ├── react_agent.py     # The ReAct loop, prompt builder, and response parser
│   └── llm.py             # Ollama client — sends messages, returns text
├── tools/
│   ├── registry.py        # Tool registry — maps names to callables + descriptions
│   └── search.py          # DuckDuckGo web search implementation
└── pyproject.toml
```

### Key Design Decisions

- **`build_system_prompt()`** — The system prompt is built once and injected with `TOOL_DESCRIPTIONS` from the registry. This keeps tool definitions as the single source of truth.
- **`parse_llm_response()`** — Uses regex rather than string splitting to handle minor formatting variations the LLM might produce.
- **`stop: ["Observation:"]`** — The Ollama call is stopped the moment the LLM tries to generate its own observation. This forces tool execution to happen in Python, not hallucinated inside the model.
- **`temperature: 0.1`** — Kept intentionally low. Structured output (Thought/Action/Final Answer format) requires determinism, not creativity.

---

## 🤖 Running the Project

### 1. Install Dependencies

```bash
pip install ddgs requests rich
```

Or with `uv`:

```bash
uv sync
```

### 2. Start Ollama and Pull a Model

Make sure [Ollama](https://ollama.com/) is installed and running locally.

```bash
ollama serve
ollama pull qwen2.5:7b
```

> You can swap the model in `agents/llm.py` by changing `MODEL_NAME`. Any Ollama-compatible chat model works.

### 3. Run the Agent

```bash
python index.py
```

You'll see a styled terminal prompt. Type any research question and watch the ReAct loop run step by step:

```
🧠 ReAct Web Search Agent
Your question: Who won the 2024 Formula 1 championship?

---- Step 1 -------
🤖 LLM Response:
  Thought: I need to search for the 2024 Formula 1 championship winner.
  Action: web_search
  Action Input: 2024 Formula 1 championship winner

🔧 Tool: web_search
👁️  Observation: Max Verstappen won the 2024 Formula 1 Drivers' Championship...

---- Step 2 -------
✅ Final Answer: Max Verstappen won the 2024 Formula 1 World Drivers' Championship.
```

---

## 💡 What You'll Learn Using This Repo

- What a ReAct loop actually is — and why it works
- How message history functions as an agent's working memory
- Why stopping the LLM at `Observation:` is critical to preventing hallucination
- How few-shot examples inside tool descriptions improve structured output
- How to build a tool registry that lets you add capabilities without modifying the agent
- How to design a self-correcting agent that recovers from bad LLM output

---

## ⚠️ Known Limitations

- DuckDuckGo's API has limited coverage for simple factual questions (capitals, historical facts, first presidents). For those, a knowledge-base tool would be more effective.
- The agent has no persistent memory across sessions — each run starts fresh.
- Max steps default to 6. Complex multi-hop questions may need this raised.

---

## 🎯 Why This Project Matters

This project demonstrates:
- **Agent Architecture from First Principles** — not wrapping a framework, but understanding why each piece exists
- **Prompt Engineering for Structured Output** — system prompt design, few-shot examples, stop tokens
- **Debuggability** — because every component is explicit, you can inspect exactly what the LLM sees and why it made each decision
- **Extensibility** — adding a new tool requires zero changes to the agent core

Whether you're interviewing for an AI engineering role or building your first autonomous agent, this repo shows **how the machine actually thinks** — step by step.

---

## 🛣️ Roadmap / Ideas for Next Steps

- Add a `calculator` tool for math queries
- Add a `wikipedia_lookup` tool for factual knowledge gaps DuckDuckGo misses
- Persist message history across sessions for multi-turn conversations
- Build a minimal Streamlit or FastAPI interface
- Swap in the Claude or OpenAI API alongside Ollama for comparison

---

## 📬 Contact

Created by [Eshwar Prasad Yaddanapudi](https://github.com/yesprasad).  
Connect with me on [LinkedIn](https://www.linkedin.com/in/eshwarprasadyaddanapudi/)  
Open to opportunities and collaborations around AI, backend architecture, and platform engineering.
