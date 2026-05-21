# Development Walkthrough

This document explains how to study the codebase while building and running it.

The project is intentionally small. Read it in the order below.

## 1. Start With the State

Open `app/state.py` first.

Why:

- LangGraph systems are easiest to understand through shared state.
- Every node reads from state and writes part of it back.

What to look at:

- `topic`: the user input
- `source_dump`: raw evidence collected for the topic
- `research_notes`: organized notes from the researcher
- `summary`: compressed version of the notes
- `checked_summary`: summary after verification
- `final_report`: finished report
- `warnings`: runtime cautions such as missing live search

If you understand the state, the rest of the graph becomes much easier to follow.

## 2. Understand the Model Client

Open `app/llm.py` next.

Why:

- every agent node depends on the same LLM connection
- this file is the bridge to LM Studio

What to study:

- environment variables for base URL, API key, and model name
- why the code fails early if `LM_STUDIO_MODEL` is missing
- why temperature is kept low for a research workflow

Key point:

This file does not define agent behavior. It only defines how your app talks to the model.

## 3. Read the Prompts as Contracts

Open `app/prompts.py`.

Why:

- each role is defined by its prompt boundary
- the prompts tell you what each agent is allowed to do

What to study:

- how the Researcher is told to extract evidence instead of writing prose
- how the Summarizer is told not to add facts
- how the Fact-Checker is told to remove unsupported claims
- how the Writer is told to use only checked material

Key point:

Good multi-agent systems are usually good role boundaries plus good state design.

## 4. Study the Evidence Layer

Open `app/tools.py`.

Why:

- the project needs source material to behave like a research assistant
- this file decides how evidence enters the graph

What to study:

- what happens when `TAVILY_API_KEY` is missing
- how the function returns both source data and warnings
- why the fallback mode is useful for learning but weak for real fact-checking

Key point:

If there are no sources, the downstream nodes cannot truly verify anything.

## 5. Read the Nodes One by One

Open the files in `app/nodes/`.

Read them in this order:

1. `researcher.py`
2. `summarizer.py`
3. `fact_checker.py`
4. `writer.py`

For each node, ask:

- what state fields does it consume?
- what state fields does it return?
- what role prompt does it use?
- is the responsibility narrow and clear?

### Researcher

Purpose:

- takes topic plus source material
- produces structured research notes

### Summarizer

Purpose:

- takes research notes
- produces a concise structured summary

### Fact-Checker

Purpose:

- compares summary against sources
- outputs a corrected version

### Writer

Purpose:

- converts checked material into the final report

The important lesson is that each node does one job.

## 6. Then Read the Graph

Open `app/graph.py`.

Why:

- this is where the workflow becomes explicit

What to study:

- `build_graph()` creates one LLM client and one graph
- small wrapper functions adapt each node to the graph runtime
- edges define the sequence from Researcher to Writer

Key point:

This is the place where LangGraph adds value. The graph controls execution and state flow.

Current flow:

```text
START -> researcher -> summarizer -> fact_checker -> writer -> END
```

## 7. Finish With the Entry Point

Open `app/main.py` last.

Why:

- this file shows how a user interacts with the system
- it prepares the initial state and prints the result

What to study:

- argument parsing with `--topic`
- initial state values
- warning output before the final report
- invocation of the compiled graph app

Key point:

This is the thinnest possible runtime layer. That is a good design for a first version.

## 8. How to Run It for Learning

Use this sequence:

1. copy `.env.example` to `.env`
2. configure the LM Studio model name
3. optionally add `TAVILY_API_KEY`
4. install dependencies with `pip install -r requirements.txt`
5. run:

```bash
python -m app.main --topic "Impact of small language models on edge devices"
```

## 9. What to Observe During the First Run

Do not only look at the final report.

Inspect these questions:

- Did the researcher produce useful notes?
- Did the summarizer preserve nuance?
- Did the fact-checker become more cautious when evidence was weak?
- Did the writer stay within the checked summary?
- Did warnings appear when live search was unavailable?

These questions are more important than whether the report sounds impressive.

## 10. Good Next Improvements

After you understand the current version, the best next changes are:

1. print intermediate state for debugging
2. save the final report to a markdown file
3. add conditional retry when fact-checking flags major issues
4. support local document files instead of web search
5. add structured output validation

## 11. Best Way to Learn From This Project

Use a change-and-observe workflow:

1. change one prompt
2. run one topic
3. inspect the behavior change
4. adjust one node at a time

Do not modify every file at once. Small changes teach you more.

## 12. Summary

Study the project in this order:

1. `app/state.py`
2. `app/llm.py`
3. `app/prompts.py`
4. `app/tools.py`
5. `app/nodes/`
6. `app/graph.py`
7. `app/main.py`

That reading order mirrors the real architecture:

- data shape
- model connection
- role definitions
- evidence source
- agent behavior
- workflow control
- application entry