import json
from pathlib import Path

from src.agent import ask

GOLDEN = Path(__file__).resolve().parent / "golden_set.json"


def check(case: dict, result: dict) -> list[str]:
    """Return a list of failure reasons (empty list = pass)."""
    problems = []
    answer = result["answer"] or ""

    missing_tools = [t for t in case["must_call"] if t not in result["tools_used"]]
    if missing_tools:
        problems.append(f"did not call {missing_tools} (called {result['tools_used']})")

    missing_text = [s for s in case["answer_contains"] if s not in answer]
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
    passed = 0
    for case in cases:
        result = ask(case["question"])
        problems = check(case, result)
        passed += not problems
        print(("PASS" if not problems else "FAIL"), case["id"])
        for p in problems:
            print("     -", p)
        if problems:
            print("     answer:", (result["answer"] or "")[:200])            
    print(f"\nscore: {passed}/{len(cases)}")


if __name__ == "__main__":
    main()