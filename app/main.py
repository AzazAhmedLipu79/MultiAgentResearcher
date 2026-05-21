import argparse
from pathlib import Path
import re
import sys
import threading
import time

from app.graph import build_graph


class ProgressDisplay:
    STAGE_LABELS = {
        "researcher": "Researcher",
        "summarizer": "Summarizer",
        "fact_checker": "Fact Checker",
        "writer": "Writer",
    }

    def __init__(self) -> None:
        self._current_stage = "starting"
        self._status = "idle"
        self._stop_event = threading.Event()
        self._lock = threading.Lock()
        self._thread = threading.Thread(target=self._render, daemon=True)

    def start(self) -> None:
        self._thread.start()

    def update(self, stage: str, status: str) -> None:
        with self._lock:
            self._current_stage = stage
            self._status = status
        if status == "done":
            self._print_status(stage, "done")
        elif status == "error":
            self._print_status(stage, "error")

    def stop(self) -> None:
        self._stop_event.set()
        self._thread.join(timeout=0.2)
        sys.stdout.write("\r" + " " * 80 + "\r")
        sys.stdout.flush()

    def _render(self) -> None:
        frames = ["|", "/", "-", "\\"]
        index = 0
        while not self._stop_event.is_set():
            with self._lock:
                stage = self._format_stage(self._current_stage)
                status = self._status

            if status == "start":
                line = f"[{frames[index % len(frames)]}] Running {stage}..."
            elif status == "idle":
                line = "[ ] Preparing workflow..."
            else:
                line = "[ ] Preparing next stage..."

            sys.stdout.write("\r" + line.ljust(80))
            sys.stdout.flush()
            time.sleep(0.12)
            index += 1

    def _print_status(self, stage: str, status: str) -> None:
        label = self._format_stage(stage)
        prefix = "done" if status == "done" else "failed"
        sys.stdout.write("\r" + " " * 80 + "\r")
        print(f"[{prefix}] {label}")

    def _format_stage(self, stage: str) -> str:
        return self.STAGE_LABELS.get(stage, stage.replace("_", " ").title())


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the Multi-Agent Research Assistant.")
    parser.add_argument("topic_parts", nargs="*", help="Research topic to investigate.")
    parser.add_argument("--topic", help="Research topic to investigate.")
    parser.add_argument("--output", help="Optional path to save the final report.")
    parser.add_argument(
        "--show-steps",
        action="store_true",
        help="Print intermediate graph outputs before the final report.",
    )
    return parser.parse_args()


def resolve_topic(args: argparse.Namespace) -> str:
    if args.topic:
        return args.topic.strip()

    topic = " ".join(args.topic_parts).strip()
    if topic:
        return topic

    raise SystemExit("Provide a topic as positional text or with --topic.")


def build_initial_state(topic: str) -> dict:
    return {
        "topic": topic,
        "source_dump": "",
        "research_notes": "",
        "summary": "",
        "checked_summary": "",
        "final_report": "",
        "warnings": [],
    }


def slugify_topic(topic: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")
    return slug or "research-report"


def default_output_path(topic: str) -> Path:
    return Path("reports") / f"{slugify_topic(topic)}.md"


def derive_title(topic: str, result: dict) -> str:
    first_line = result["final_report"].splitlines()[0].strip() if result["final_report"].strip() else ""
    if first_line:
        cleaned = first_line.lstrip("#").strip()
        if cleaned:
            return cleaned
    return f"Research Report: {topic}"


def build_markdown_report(topic: str, result: dict) -> str:
    title = derive_title(topic, result)
    warnings = result.get("warnings", [])
    warning_lines = "\n".join(f"- {warning}" for warning in warnings) if warnings else "- None"

    return f"""# {title}

## What Was Asked

- Topic: {topic}
- Goal: Produce a researched, summarized, checked, and written report using the multi-agent workflow.

## What Happened

### Research Notes

{result['research_notes']}

### Summary

{result['summary']}

### Checked Summary

{result['checked_summary']}

### Warnings

{warning_lines}

## Conclusion

{result['final_report']}
"""


def write_output(path_str: str, content: str) -> None:
    path = Path(path_str).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def print_steps(result: dict) -> None:
    sections = [
        ("Research Notes", result["research_notes"]),
        ("Summary", result["summary"]),
        ("Checked Summary", result["checked_summary"]),
    ]

    for title, content in sections:
        print(f"== {title} ==")
        print(content)
        print()


def main() -> None:
    args = parse_args()
    topic = resolve_topic(args)
    progress = ProgressDisplay()
    app = build_graph(progress_callback=progress.update)

    print(f"Topic: {topic}")
    progress.start()
    try:
        result = app.invoke(build_initial_state(topic))
    finally:
        progress.stop()

    if result["warnings"]:
        print("Warnings:")
        for warning in result["warnings"]:
            print(f"- {warning}")
        print()

    if args.show_steps:
        print_steps(result)

    print(result["final_report"])

    output_path = Path(args.output).expanduser() if args.output else default_output_path(topic)
    markdown_report = build_markdown_report(topic, result)
    write_output(str(output_path), markdown_report)
    print(f"\nSaved report to {output_path}")


if __name__ == "__main__":
    main()