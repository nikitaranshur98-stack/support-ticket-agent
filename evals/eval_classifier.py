import json
import time
from collections import Counter
from pathlib import Path

from src.nodes.classifier import classify_ticket

HERE = Path(__file__).resolve().parent
TICKETS = json.loads((HERE / "tickets.json").read_text(encoding="utf-8"))


def classify_with_retry(message: str, attempts: int = 3):
    for attempt in range(attempts):
        try:
            return classify_ticket({"message": message})
        except Exception as error:
            if attempt == attempts - 1:
                raise
            print(f"  (retrying after {type(error).__name__})")
            time.sleep(5 * (attempt + 1))


def main():
    category_correct = 0
    priority_correct = 0
    per_category_total = Counter()
    per_category_correct = Counter()
    failures = []

    for ticket in TICKETS:
        got = classify_with_retry(ticket["message"])

        category_ok = got["category"] == ticket["category"]
        priority_ok = got["priority"] == ticket["priority"]

        category_correct += category_ok
        priority_correct += priority_ok
        per_category_total[ticket["category"]] += 1
        per_category_correct[ticket["category"]] += category_ok

        if not (category_ok and priority_ok):
            failures.append(
                {
                    "id": ticket["id"],
                    "message": ticket["message"],
                    "expected": f'{ticket["category"]} / {ticket["priority"]}',
                    "got": f'{got["category"]} / {got["priority"]}',
                }
            )
        time.sleep(1)

    total = len(TICKETS)
    print(f"\nCategory accuracy: {category_correct}/{total} = {category_correct / total:.0%}")
    print(f"Priority accuracy: {priority_correct}/{total} = {priority_correct / total:.0%}")

    print("\nCategory accuracy by expected category:")
    for category in ["billing", "refund", "technical", "other"]:
        c, t = per_category_correct[category], per_category_total[category]
        print(f"  {category:<10} {c}/{t}")

    print(f"\nMistakes ({len(failures)}):")
    for f in failures:
        print(f'  #{f["id"]}: {f["message"]}')
        print(f'      expected {f["expected"]} | got {f["got"]}')

    summary = {
        "category_accuracy": category_correct / total,
        "priority_accuracy": priority_correct / total,
        "tickets": total,
        "failures": failures,
    }
    (HERE / "last_results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()



