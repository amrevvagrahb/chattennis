import json
from pathlib import Path

from src.agent import ask

GOLDEN = Path(__file__).resolve().parent / "golden_set.json"


def has(option, answer: str) -> bool:
    """option is a string, or a list of alternatives where any one is enough."""
    options = option if isinstance(option, list) else [option]
    return any(o in answer for o in options)


def check(case: dict, result: dict) -> list[str]:
    """Return a list of failure reasons (empty list = pass)."""
    problems = []
    answer = result["answer"] or ""

    missing_tools = [t for t in case["must_call"] if t not in result["tools_used"]]
    if missing_tools:
        problems.append(f"did not call {missing_tools} (called {result['tools_used']})")

    missing_text = [o for o in case["answer_contains"] if not has(o, answer)]
    if missing_text:
        problems.append(f"answer missing {missing_text}")

    asked = "?" in answer
    if case["expect_clarifying"] and not asked:
        problems.append("expected a clarifying question")
    if not case["expect_clarifying"] and asked:
        problems.append("asked a question when it should have answered")

    return problems


def main() -> None:
    cases = json.loads(GOLDEN.read_text(encoding="utf-8"))
    passed = scored = skipped = 0
    for case in cases:
        if case.get("out_of_scope"):
            skipped += 1
            print("SKIP", case["id"], "(needs the LLM grader)")
            continue
        result = ask(case["question"])
        problems = check(case, result)
        scored += 1
        passed += not problems
        print(("PASS" if not problems else "FAIL"), case["id"])
        for p in problems:
            print("     -", p)
        if problems:
            print("     answer:", (result["answer"] or "")[:200])
    print(f"\nscore: {passed}/{scored}  (skipped {skipped})")



if __name__ == "__main__":
    main()