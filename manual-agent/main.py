import argparse
import json
import time
from pathlib import Path

from agent.loop import MAX_STEPS, run_agent
from baseline import one_shot_answer


def save_json(prefix: str, payload: dict) -> Path:
    Path("traces").mkdir(exist_ok=True)
    path = Path("traces") / f"{prefix}_{time.strftime('%Y%m%d_%H%M%S')}.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="Мінімальний AI-агент (ЛР 1)")
    parser.add_argument("goal", help="мета агента в лапках")
    parser.add_argument("--mode", choices=["agent", "oneshot"], default="agent")
    parser.add_argument("--max-steps", type=int, default=MAX_STEPS,
                        help=f"ліміт кроків циклу (типово {MAX_STEPS})")
    args = parser.parse_args()

    started = time.perf_counter()
    if args.mode == "oneshot":
        answer = one_shot_answer(args.goal)
        seconds = round(time.perf_counter() - started, 2)
        print(answer)
        print(f"\n[one-shot] LLM calls: 1, time: {seconds:.2f} s")
        path = save_json("oneshot", {"goal": args.goal, "llm_calls": 1,
                                     "seconds": seconds, "answer": answer})
        print(f"result saved: {path}")
        return

    state = run_agent(args.goal, max_steps=args.max_steps)
    seconds = round(time.perf_counter() - started, 2)
    print("\nFINAL ANSWER:\n" + (state.final_answer or ""))
    print(f"\n[agent] steps: {state.step}, LLM calls: {state.llm_calls}, "
          f"stop: {state.stop_reason}, time: {seconds:.2f} s")
    path = save_json("trace", {
        "goal": state.goal,
        "stop_reason": state.stop_reason,
        "steps": state.step,
        "llm_calls": state.llm_calls,
        "seconds": seconds,
        "final_answer": state.final_answer,
        "trace": state.trace,
    })
    print(f"trace saved: {path}")


if __name__ == "__main__":
    main()
