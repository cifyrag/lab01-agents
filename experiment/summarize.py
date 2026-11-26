"""Collects the measurable metrics of the experiment from experiment/raw/*.log.

Correctness, groundedness and hallucination are graded by hand in results.md.
Usage: uv run --project manual-agent python experiment/summarize.py
"""

import json
import re
from pathlib import Path

RAW = Path(__file__).parent / "raw"


def adk_events(text: str) -> list[dict]:
    events, depth, start = [], 0, None
    for i, ch in enumerate(text):
        if ch == "{" and (depth or text[i - 1] == "\n"):
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}" and depth:
            depth -= 1
            if depth == 0:
                try:
                    events.append(json.loads(text[start:i + 1]))
                except json.JSONDecodeError:
                    pass
    return events


def adk_row(text: str) -> dict:
    model_events = [e for e in adk_events(text) if "modelVersion" in e]
    calls = sum(1 for e in model_events for p in e["content"]["parts"] if "functionCall" in p)
    tokens = sum(e.get("usageMetadata", {}).get("totalTokenCount", 0) for e in model_events)
    seconds = float(re.search(r"ADK wall time: ([\d.]+) s", text).group(1))
    answer = "".join(p.get("text", "") for e in model_events for p in e["content"]["parts"])
    return {"llm_calls": len(model_events), "actions": calls, "seconds": seconds,
            "tokens": tokens, "answer": answer.strip()}


def agent_row(text: str) -> dict:
    m = re.search(r"\[agent\] steps: (\d+), LLM calls: (\d+), stop: (\w+), time: ([\d.]+) s", text)
    trace = json.loads(Path(__file__).parent.parent.joinpath(
        "manual-agent", re.search(r"trace saved: (\S+)", text).group(1)).read_text())
    actions = sum(1 for r in trace["trace"] if r["action"] == "lookup_normal_form")
    return {"llm_calls": int(m.group(2)), "actions": actions, "seconds": float(m.group(4)),
            "stop": m.group(3), "trajectory": " -> ".join(
                r["action"] + (f"({r['arguments']['name']})" if r["action"] == "lookup_normal_form" else "")
                for r in trace["trace"]), "answer": trace["final_answer"]}


def oneshot_row(text: str) -> dict:
    path = re.search(r"result saved: (\S+)", text).group(1)
    data = json.loads(Path(__file__).parent.parent.joinpath("manual-agent", path).read_text())
    return {"llm_calls": 1, "actions": 0, "seconds": data["seconds"], "answer": data["answer"]}


rows = {}
for q in range(1, 6):
    rows[q] = {
        "oneshot": oneshot_row((RAW / f"q{q}_oneshot.log").read_text()),
        "agent": agent_row((RAW / f"q{q}_agent.log").read_text()),
        "adk": adk_row((RAW / f"q{q}_adk.log").read_text()),
    }
(Path(__file__).parent / "metrics.json").write_text(
    json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
for q, systems in rows.items():
    for name, r in systems.items():
        print(q, name, r["llm_calls"], r["actions"], r["seconds"], r.get("tokens", ""), r.get("trajectory", ""))
