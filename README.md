# Multi-Agent Research Assistant

This project is a minimal study scaffold for building a Multi-Agent Research Assistant with LangChain, LangGraph, and LM Studio.

Read the study guide first:

- `STUDY_AND_BUILD_GUIDE.md`

Then use this project to understand the code flow:

- `app/state.py`: shared graph state
- `app/llm.py`: LM Studio model client
- `app/prompts.py`: role prompts
- `app/tools.py`: search helper
- `app/nodes/`: agent nodes
- `app/graph.py`: workflow definition
- `app/main.py`: entry point

## Setup

1. Create a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and fill in values.
4. Start LM Studio and enable the OpenAI-compatible local server.
5. Run the app:

```bash
python -m app.main --topic "Impact of small language models on edge devices"
```

Or run it directly from the project root:

```bash
./research "Impact of small language models on edge devices"
```

Useful CLI options:

```bash
./research "Impact of small language models on edge devices" --show-steps
./research --topic "Impact of small language models on edge devices" --output outputs/report.md
```

By default, each run also saves a structured Markdown report under `reports/` with a title derived from the topic. The saved report includes:

- `What Was Asked`
- `What Happened`
- `Conclusion`

## Notes

- If `TAVILY_API_KEY` is missing, the app still runs, but the researcher will only use the topic and will warn that live search is disabled.
- The CLI automatically loads `.env` if present, otherwise it falls back to `.env.example`.
- Keep the first version simple. The point is to understand the graph and node responsibilities.