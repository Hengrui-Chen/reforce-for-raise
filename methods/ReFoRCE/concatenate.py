import pandas as pd
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path("/home/hengrui/reforce/ReFoRCE/methods/ReFoRCE/output/openai")
RUN_PATTERN = "gpt-4o-mini-BIRD-log-20260204-095707-round-*"
OUTPUT_DIR = Path("/home/hengrui/reforce/ReFoRCE/methods/ReFoRCE/output/openai/0204batch2") / "merged_by_question"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# question_name -> list of (round_id, csv_path)
question_files = defaultdict(list)

# collect all result.csv
for run_dir in sorted(BASE_DIR.glob(RUN_PATTERN)):
    round_id = run_dir.name.split("-")[-1]
    for qdir in run_dir.iterdir():
        csv_path = qdir / "result.csv"
        if csv_path.exists():
            question_files[qdir.name].append((round_id, csv_path))

# concatenate per question
for question, items in question_files.items():
    dfs = []
    for round_id, csv_path in sorted(items, key=lambda x: int(x[0])):
        df = pd.read_csv(csv_path)
        df["round_id"] = int(round_id)   # optional but VERY useful
        dfs.append(df)

    merged = pd.concat(dfs, ignore_index=True)
    out_path = OUTPUT_DIR / f"{question}.csv"
    merged.to_csv(out_path, index=False)

    print(f"[OK] {question}: {len(dfs)} runs → {out_path}")
