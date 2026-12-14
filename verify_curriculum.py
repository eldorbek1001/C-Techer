"""Compile and run each distinct bundled C++ example against its recorded output."""

import json
from pathlib import Path

from app.core.compiler import CompilerService


lessons = json.loads(Path("app/data/curriculum.json").read_text(encoding="utf-8"))
service = CompilerService()
seen = set()
failures = []
for lesson in lessons:
    for example in lesson["examples"]:
        if example["code"] in seen:
            continue
        seen.add(example["code"])
        result = service.compile(example["code"], run=True)
        expected = example["output"].strip()
        actual = result.output.strip()
        if not result.ok or expected != actual:
            failures.append({
                "lesson": lesson["id"], "title": example["title"],
                "error": result.error, "expected": expected, "actual": actual,
            })

# The compiler service must return on a non-terminating program.
guard = service.compile("int main() { while (true) {} }", run=True, timeout=2)
if not guard.timed_out:
    failures.append({"check": "infinite loop timeout", "error": guard.error})

print(f"Distinct C++ examples checked: {len(seen)}")
print("Infinite-loop execution timeout: " + ("OK" if guard.timed_out else "FAILED"))
print(f"Failures: {len(failures)}")
for failure in failures:
    print(failure)
raise SystemExit(bool(failures))
