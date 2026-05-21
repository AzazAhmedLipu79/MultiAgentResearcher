# How State And Memory Work In This Project

## What This Report Covers

This report explains how the current Multi-Agent Research Assistant handles:

- state during a single run
- memory across multiple runs
- what is saved permanently
- what is only temporary
- what would need to change if you want real long-term memory

## Executive Summary

The current project uses **shared runtime state**, not full long-term memory.

That means:

- each run starts with a fresh state object
- LangGraph passes that state from one node to the next
- each node reads some fields and writes new fields
- when the run ends, the working state is gone
- only the final markdown report remains on disk

So the system is stateful **inside one execution**, but it is not memory-driven **across executions**.

## The Core State Object

The shared graph state is defined in `app/state.py` as `ResearchState`.

It contains these fields:

- `topic`: the user request for the current run
- `source_dump`: raw source material gathered from web search
- `research_notes`: the researcher's organized notes
- `summary`: the summarizer's condensed version of the notes
- `checked_summary`: the fact-checker's corrected version
- `final_report`: the writer's finished output
- `warnings`: non-fatal runtime warnings

This object is the central data structure for the workflow.

## How State Flows Through The Graph

The graph is built in `app/graph.py`.

The workflow is linear:

```text
START -> researcher -> summarizer -> fact_checker -> writer -> END
```

Each node receives the current state and returns only the fields it updates.

LangGraph merges those returned updates into the shared state.

That is the key idea:

- state is not copied into unrelated custom objects per agent
- state is not stored in a database
- state is not remembered after the run ends
- state is progressively enriched as the graph moves forward

## What Each Stage Reads And Writes

### 1. Initial State

Created in `app/main.py` by `build_initial_state(topic)`.

At the beginning of a run:

- `topic` is set from the CLI input
- all text fields start empty
- `warnings` starts as an empty list

This means every execution begins cleanly.

### 2. Researcher Stage

Defined in `app/graph.py` and `app/nodes/researcher.py`.

What it reads:

- `topic`

What it also gathers outside the state:

- `source_dump` from `search_web(topic)` in `app/tools.py`

What it writes back:

- `source_dump`
- `research_notes`
- `warnings`

This stage is the first place where the initially empty state becomes useful.

### 3. Summarizer Stage

Defined in `app/nodes/summarizer.py`.

What it reads:

- `research_notes`

What it writes:

- `summary`

This stage depends entirely on the output of the researcher.

### 4. Fact-Checker Stage

Defined in `app/nodes/fact_checker.py`.

What it reads:

- `source_dump`
- `summary`

What it writes:

- `checked_summary`

This is important because it shows that fact-checking is based on prior state, not on an independent memory system.

### 5. Writer Stage

Defined in `app/nodes/writer.py`.

What it reads:

- `topic`
- `checked_summary`

What it writes:

- `final_report`

At this point, the state contains the full run history in its latest derived form.

## What Counts As Memory In The Current Project

There are three different concepts that people often mix together:

### 1. Runtime State

This project definitely has runtime state.

Examples:

- the current topic
- the source dump
- the intermediate summaries
- the final report

This state lives only while the process is running.

### 2. Configuration Memory

The project loads environment values from `.env` or `.env.example` in `app/llm.py`.

Examples:

- `LM_STUDIO_BASE_URL`
- `LM_STUDIO_API_KEY`
- `LM_STUDIO_MODEL`
- `TAVILY_API_KEY`

This is not conversation memory. It is persistent configuration.

### 3. Saved Output

The CLI saves a structured markdown report into `reports/`.

That is persistent output on disk.

It is also not real memory in the agent sense, because future runs do not automatically read those reports back into the graph.

## What The Project Does Not Have Right Now

The current project does **not** have:

- chat history memory across runs
- user profile memory
- persistent LangGraph checkpoint storage
- vector database memory
- retrieval over old reports
- session resume support
- agent-to-agent memory beyond the shared state object

This matters because many people assume "multi-agent" means the system remembers previous work. In this codebase, it does not.

## What Happens At The End Of A Run

At the end of execution in `app/main.py`:

- the final report is printed to the terminal
- a markdown report is written to `reports/...`
- the in-memory graph state disappears when the process exits

So the only durable artifact is the saved report file.

## The Role Of LangGraph Here

LangGraph is managing **workflow and state passing**, not long-term memory.

In this project, LangGraph provides:

- a typed shared state shape
- node orchestration
- ordered execution
- state updates between nodes

It is not currently being used with a persistence backend or checkpoint store.

That is why this app behaves like a pipeline, not like a resumable memory system.

## The Role Of The LLM

The model connection is created once in `app/graph.py` through `get_llm()`.

Each node calls the same LLM client, but with different prompts and different pieces of state.

This means:

- the model is reused across stages
- the state is what changes between stages
- the node prompt decides how the current state is interpreted

The model itself is not storing project memory.

## Progress Display Is Not Memory

The terminal loader in `app/main.py` only shows execution progress.

It tracks:

- what stage is running
- whether the stage finished or failed

It does not store research content, and it does not change how state persists.

## Practical Mental Model

The clean way to think about this project is:

- `ResearchState` is the working notebook for one run
- LangGraph is the workflow manager that passes the notebook forward
- each node writes one section of the notebook
- the saved markdown file is the final export
- there is no long-term memory unless you explicitly add one

## Limitations Of The Current State Model

The current approach is good for learning, but it has limits.

### 1. No Cross-Run Recall

If you run the assistant twice on related topics, the second run starts from zero.

### 2. No Resume Capability

If the run stops during fact-checking, the graph does not resume from that point later.

### 3. No Retrieval Of Past Knowledge

Old reports are saved, but they are not loaded automatically into future runs.

### 4. Single Shared State Only

All coordination is done through one state object. There is no separate memory per agent.

## If You Want Real Memory, What Should Be Added

If your goal is true memory, you need to add one or more of these layers.

### Option 1: Persistent Checkpointing

Add LangGraph checkpoint storage so the graph can persist and resume execution state.

This gives you:

- resumable workflows
- saved intermediate state
- better debugging of long runs

### Option 2: File-Based Memory

Store structured intermediate results on disk and reload them intentionally.

Examples:

- previous research notes
- prior checked summaries
- report metadata

This is simple and easy to study.

### Option 3: Retrieval Memory

Embed past reports or notes into a vector store and retrieve relevant context in future runs.

This gives you:

- cross-run knowledge reuse
- topic continuity
- history-aware research

### Option 4: User Memory

Store user preferences such as:

- preferred report style
- preferred report length
- preferred citation style
- favorite topic categories

That would make the assistant adapt across sessions.

## Best Next Step If You Want To Learn Memory Properly

The best next upgrade is **not** a vector database first.

The best next upgrade is:

1. save intermediate state as JSON for each run
2. reload that JSON when needed
3. then add checkpointing or retrieval later

That path will teach you the difference between:

- workflow state
- durable state
- retrieval memory
- user memory

in a much clearer way.

## Final Conclusion

This project currently has **shared LangGraph state for one execution**, but **no true persistent memory system**.

So the correct summary is:

- it is stateful during a run
- it is not memoryful across runs
- saved markdown reports are outputs, not agent memory
- if you want long-term memory, you must explicitly build it

That distinction is the main thing to understand before expanding the project.