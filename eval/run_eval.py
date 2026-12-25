import csv
import time
from pathlib import Path

from backend.extractor.llm import (
    SUPER_MEGA_HYPER_INTELLIGENT_MODEL_XXX,
    compare_placeholders,
    find_llm_entities,
    improve_prompt,
)
from backend.extractor.redactor import redact
from backend.extractor.regex_rules import find_regex_entities
from datetime import datetime

CASES = Path(__file__).parent / "cases.csv"


def split_cell(cell: str) -> list[str]:
    return [v for v in cell.split("|") if v]


results = []

with CASES.open(newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        text = row["text"]

        start = time.perf_counter()
        entities = find_regex_entities(text) + find_llm_entities(text)
        redacted, _ = redact(text, entities)
        extract_s = time.perf_counter() - start

        leaks = [v for v in split_cell(row["must_redact"]) if v in redacted]
        over_redacted = [v for v in split_cell(row["must_keep"]) if v not in redacted]

        start = time.perf_counter()
        improved = improve_prompt(redacted)
        improve_s = time.perf_counter() - start
        missing, extra = compare_placeholders(redacted, improved)

        results.append(
            {
                "id": row["id"],
                "redacted_text": redacted,
                "leaks": "|".join(leaks),
                "over_redacted": "|".join(over_redacted),
                "extract_s": round(extract_s, 2),
                "improved_text": improved,
                "missing": "|".join(sorted(missing)),
                "extra": "|".join(sorted(extra)),
                "improve_s": round(improve_s, 2),
            }
        )
        print(
            f"{row['id']}: leaks={leaks} over={over_redacted} missing={sorted(missing)} extra={sorted(extra)}"
        )

results_dir = Path(__file__).parent / "results"
results_dir.mkdir(exist_ok=True)

model_name = SUPER_MEGA_HYPER_INTELLIGENT_MODEL_XXX.replace(":", "-").replace("/", "-")
stamp = datetime.now().strftime("%Y-%m-%d_%H%M")
out_path = results_dir / f"{stamp}_{model_name}.csv"

with out_path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

total = len(results)
leak_cases = sum(1 for r in results if r["leaks"])
over_cases = sum(1 for r in results if r["over_redacted"])
placeholder_cases = sum(1 for r in results if r["missing"] or r["extra"])
avg_extract = sum(r["extract_s"] for r in results) / total
avg_improve = sum(r["improve_s"] for r in results) / total

print()
print(f"model:              {SUPER_MEGA_HYPER_INTELLIGENT_MODEL_XXX}")
print(f"cases:              {total}")
print(f"leaks:              {leak_cases}/{total}")
print(f"over-redacted:      {over_cases}/{total}")
print(f"placeholder errors: {placeholder_cases}/{total}")
print(f"avg extract:        {avg_extract:.2f}s")
print(f"avg improve:        {avg_improve:.2f}s")
print(f"saved to:           {out_path}")
