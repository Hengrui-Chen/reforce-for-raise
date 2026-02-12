import json
import sys
from pathlib import Path


def transform(input_path: Path, output_path: Path):
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Input: dict[str, dict]
    # Output: list[dict]
    output = []
    for instance_id, item in data.items():
        output.append({
            "instance_id": instance_id,
            "db_id": item.get("dataset"),
            "question": item.get("question"),
        })

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python transform.py input.json output.json")
        sys.exit(1)

    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])

    transform(input_path, output_path)
