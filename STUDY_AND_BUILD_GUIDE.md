# Multi-Agent Research Assistant

This document is a study guide and a practical build guide for creating a simple Multi-Agent Research Assistant using LangChain, LangGraph, and LM Studio.

The goal is not just to make it run. The goal is to understand:

- what each tool does
- how multi-agent systems actually work
- how to build the project in small, testable steps
- where the common mistakes are

## 1. Project Goal

You want to build a system where several specialized AI roles collaborate on a research topic:

- Researcher: collects and organizes source material
- Summarizer: compresses findings into a clean structure
- Fact-Checker: removes weak or unsupported claims
- Writer: turns verified notes into a final report

LangGraph manages the workflow and shared state between these roles.

## 2. What Each Tool Is Responsible For

### LangChain

Use LangChain for:

- connecting to the LLM
- prompt templates
- tool integration
- output handling

Think of LangChain as the layer that helps each agent talk to the model in a structured way.

### LangGraph

Use LangGraph for:

- defining the workflow between agents
- storing and updating shared state
- conditional branching
- retries and loops

Think of LangGraph as the controller of the system.

### LM Studio

Use LM Studio for:

- running the model locally
- exposing an OpenAI-compatible API endpoint
- experimenting without paying for cloud inference

Think of LM Studio as the local model server.

## 3. The Correct Mental Model

Most beginners imagine multi-agent AI as many independent agents freely chatting with each other.

That sounds interesting, but it is usually the wrong first design.

For learning and for reliable development, treat your system like this:

- each "agent" is just a role-specific node
- each node receives the current state
- each node updates part of the state
- LangGraph decides what node runs next

That means the system is closer to a controlled workflow than a spontaneous society of bots.

This is the right starting point.

## 4. High-Level Architecture

```mermaid
flowchart LR
    A[User Topic] --> B[Researcher]
    B --> C[Summarizer]
    C --> D[Fact Checker]
    D --> E[Writer]
    E --> F[Final Report]
```

### Shared State Example

Your graph should pass a shared state object such as:

```python
{
  "topic": "Impact of small language models on edge devices",
  "source_dump": "raw search results or document excerpts",
  "research_notes": "organized notes from the researcher",
  "summary": "compressed synthesis",
  "checked_summary": "verified version of the summary",
  "final_report": "polished output"
}
```

Each node should update only the fields it owns.

## 5. Recommended Learning Path

Do not start with the full multi-agent system.

Build in this order:

1. Make LM Studio answer a single prompt from Python.
2. Connect LangChain to LM Studio.
3. Build one node that generates output.
4. Build a two-node flow: Researcher -> Writer.
5. Expand to four roles.
6. Add a real search or document source.
7. Add fact-check rules and conditional retry.
8. Add a simple UI only after the backend works.

This sequence matters. If you skip steps, debugging becomes harder because too many parts can fail at once.

## 6. Development Milestones

### Milestone 1: Local Model Works

Success criteria:

- LM Studio is running
- a model is loaded
- the local server is enabled
- Python can call the endpoint and get a response

Example environment values:

```bash
LM_STUDIO_BASE_URL=http://127.0.0.1:1234/v1
LM_STUDIO_API_KEY=lm-studio
LM_STUDIO_MODEL=qwen/qwen3-8b
```

Study questions:

- What model are you loading?
- What context window does it support?
- Is it good enough at instruction following?
- Does it produce stable structured output?

### Milestone 2: LangChain Call Layer

Success criteria:

- one prompt can be sent through LangChain
- the response comes from LM Studio
- model settings are configurable

Study questions:

- What is the difference between a raw HTTP call and a LangChain model wrapper?
- Why keep temperature low for research workflows?

### Milestone 3: First LangGraph Workflow

Success criteria:

- graph state is defined
- one node reads the state
- one node returns updated state
- the graph compiles and runs end to end

Study questions:

- What is state?
- What does each node own?
- Why should nodes have clear responsibilities?

### Milestone 4: Research Pipeline

Success criteria:

- researcher produces notes
- summarizer restructures notes
- fact-checker compares against sources
- writer creates final report

Study questions:

- Which fields are raw evidence?
- Which fields are derived interpretations?
- What should the fact-checker be allowed to modify?

### Milestone 5: Reliability

Success criteria:

- bad summaries can be rejected
- unsupported claims are flagged
- failures are easier to inspect

Study questions:

- When should the graph loop back to a previous node?
- What information should be logged for debugging?

## 7. Suggested Project Structure

```text
langgraph/
├── STUDY_AND_BUILD_GUIDE.md
├── .env.example
├── requirements.txt
├── app/
│   ├── main.py
│   ├── graph.py
│   ├── state.py
│   ├── llm.py
│   ├── prompts.py
│   ├── tools.py
│   └── nodes/
│       ├── researcher.py
│       ├── summarizer.py
│       ├── fact_checker.py
│       └── writer.py
└── outputs/
    └── sample_report.md
```

Why this structure is good:

- `state.py` keeps the shared schema clear
- `nodes/` separates responsibilities cleanly
- `prompts.py` prevents prompt text from being scattered
- `graph.py` makes the workflow easy to reason about

## 8. Minimal Technology Stack

Recommended first stack:

- Python 3.11+
- LangChain
- LangGraph
- langchain-openai
- python-dotenv
- Tavily or another search provider

Install example:

```bash
pip install langchain langgraph langchain-openai python-dotenv tavily-python
```

Optional later additions:

- Streamlit for UI
- Pydantic for stricter output validation
- Markdown or PDF export
- local document ingestion instead of web search

## 9. Simple State Design

Keep the state small at first.

```python
from typing import TypedDict


class ResearchState(TypedDict):
    topic: str
    source_dump: str
    research_notes: str
    summary: str
    checked_summary: str
    final_report: str
```

Do not add ten more fields unless you need them. Too much state makes the graph harder to understand.

## 10. Agent Role Definitions

### Researcher

Purpose:

- gather evidence
- identify major themes
- extract names, dates, numbers, claims, and disagreements

Should output:

- notes, not a polished article

Bad behavior:

- writing the final report too early
- inventing sources that are not present

### Summarizer

Purpose:

- compress research notes into a structured summary

Should output:

- overview
- key findings
- evidence highlights
- open questions

Bad behavior:

- dropping important caveats
- blending evidence and opinion carelessly

### Fact-Checker

Purpose:

- compare the summary against source material
- remove unsupported claims
- mark uncertainty clearly

Should output:

- corrected summary
- optional warning notes

Bad behavior:

- pretending to verify facts without access to sources

### Writer

Purpose:

- turn the verified material into a readable report

Should output:

- title
- introduction
- sections
- conclusion
- source list

Bad behavior:

- adding claims that were not in the checked summary

## 11. Core Prompting Principle

Do not rely on vague prompts like:

```text
You are a helpful research assistant. Write a report.
```

Instead, define role, boundaries, and output shape clearly.

Example:

```text
You are the Fact-Checker.

Task:
- Compare the summary against the source material.
- Remove unsupported claims.
- Preserve cautious wording when evidence is incomplete.
- Do not add new claims.

Return:
- a corrected summary
- a short list of flagged issues
```

Better prompts reduce hallucination and make node behavior more predictable.

## 12. Minimal Workflow Example

```python
from langgraph.graph import StateGraph, START, END


graph = StateGraph(ResearchState)
graph.add_node("researcher", researcher)
graph.add_node("summarizer", summarizer)
graph.add_node("fact_checker", fact_checker)
graph.add_node("writer", writer)

graph.add_edge(START, "researcher")
graph.add_edge("researcher", "summarizer")
graph.add_edge("summarizer", "fact_checker")
graph.add_edge("fact_checker", "writer")
graph.add_edge("writer", END)

app = graph.compile()
```

This is enough for the first working version.

## 13. When to Use Conditional Edges

Add conditional routing only when you already have the linear version working.

Example use cases:

- if fact-checking fails, send work back to summarizer
- if no useful sources are found, stop early with a warning
- if the report is too short, send it back to writer

This is where LangGraph becomes more valuable than a plain script.

## 14. Search and Evidence Strategy

Your system needs evidence. Otherwise it is not really doing research.

You have three main options:

### Option A: Web Search

Good for:

- current events
- general topics
- fast demos

Tools:

- Tavily
- SerpAPI
- custom search wrapper

### Option B: Local Documents

Good for:

- private files
- curated research packs
- company knowledge bases

Examples:

- PDFs
- markdown notes
- exported articles

### Option C: Hybrid

Good for:

- combining your documents with live web results

For learning, start with one source type only.

## 15. Common Failure Modes

### Failure 1: No real source material

If the researcher has no documents or search results, the entire system becomes a chain of guesses.

### Failure 2: Agents overlap too much

If every node is asked to research, summarize, verify, and write, then you do not really have a graph. You just have repeated prompting.

### Failure 3: State is too messy

If every node writes to everything, debugging becomes painful.

### Failure 4: Model is too weak

Some small local models struggle with structured reasoning, long contexts, or instruction adherence.

### Failure 5: Fact-checking without evidence

A fact-checker must compare against something concrete.

## 16. A Good First Development Plan

### Phase 1: Environment

- install Python dependencies
- load a model in LM Studio
- confirm the endpoint works

### Phase 2: Single Node

- build one LangChain call
- generate structured research notes from a topic

### Phase 3: Graph Basics

- define state
- add two nodes
- confirm state moves correctly between them

### Phase 4: Four-Agent Workflow

- add Researcher
- add Summarizer
- add Fact-Checker
- add Writer

### Phase 5: Quality Improvements

- add conditional retry
- add output validation
- save results to markdown

## 17. Study Checklist

Use this checklist while developing:

- Do I understand what each library is doing?
- Can I explain the state fields in one sentence each?
- Can I explain why each node exists?
- Can I test each node independently?
- Do I have a real evidence source?
- Does the fact-checker only use source-backed material?
- Can I inspect the intermediate outputs?

If you cannot answer these clearly, slow down and simplify the system.

## 18. Suggested Build Order for Files

Create files in this order:

1. `requirements.txt`
2. `.env.example`
3. `app/state.py`
4. `app/llm.py`
5. `app/prompts.py`
6. `app/nodes/researcher.py`
7. `app/nodes/summarizer.py`
8. `app/nodes/fact_checker.py`
9. `app/nodes/writer.py`
10. `app/graph.py`
11. `app/main.py`

This order forces clean separation.

## 19. What You Should Study in the Code

When you start implementing, pay attention to:

- how the LLM client is initialized
- how prompts are defined and reused
- how nodes receive and return state
- how the graph edges define behavior
- how failures are surfaced

These are the parts that actually teach you how LangGraph systems are built.

## 20. Practical Advice on Model Choice

For local development, choose models that are:

- instruction tuned
- stable with structured tasks
- not too large for your hardware

If a model is weak, you may see:

- broken structure
- repeated text
- weak summarization
- poor adherence to role boundaries

That is not always your code failing. Sometimes the model is the bottleneck.

## 21. Definition of a Successful Version 1

Version 1 is successful if it can:

- accept a topic
- gather source material
- produce research notes
- summarize the notes
- verify claims against sources
- generate a readable final report

Do not require perfection in v1. Require clarity and control.

## 22. What to Build After Version 1

After the first version works, you can add:

1. a Streamlit interface
2. markdown and PDF export
3. local document upload
4. retry logic with conditional edges
5. human approval before final writing
6. citation formatting improvements
7. persistent storage of previous runs

## 23. Final Guidance

If your goal is understanding, keep the first version boring.

Make it:

- linear
- inspectable
- small
- deterministic enough to debug

Only after that should you make it smarter, more dynamic, or more autonomous.

That is the fastest path to actually learning LangChain, LangGraph, and LM Studio instead of only assembling tutorials.