import os
import csv
import json
from typing import Any, Iterable, List, Tuple, Union

def ensure_dir(p: str) -> None:
    os.makedirs(p, exist_ok=True)

def is_scalar(x: Any) -> bool:
    return isinstance(x, (str, int, float, bool)) or x is None

def normalize_cell(x: Any) -> str:
    """
    Convert a value into a stable CSV cell string.
    BIRD eval compares strings, so keep it consistent.
    """
    if x is None:
        return ""
    if isinstance(x, bool):
        return "1" if x else "0"
    if isinstance(x, (int, float)):
        # Keep numeric formatting stable; adjust if needed (e.g., round).
        return str(x)
    if isinstance(x, str):
        return x
    # fallback: JSON for lists/dicts/objects
    return json.dumps(x, ensure_ascii=False)

def answer_to_rows(ans: Any) -> Tuple[List[str], List[List[str]]]:
    """
    Returns: (header, rows)
    Header is a list of column names.
    Rows is list of row lists (strings).
    """
    # Case 1: scalar -> 1 column, 1 row
    if is_scalar(ans):
        return ["answer"], [[normalize_cell(ans)]]

    # Case 2: list/tuple -> multiple rows
    if isinstance(ans, (list, tuple)):
        if len(ans) == 0:
            # empty answer: still write a header, no rows
            return ["answer"], []

        # list of scalars -> 1 column, N rows
        if all(is_scalar(x) for x in ans):
            return ["answer"], [[normalize_cell(x)] for x in ans]

        # list of tuples/lists -> multi-column table
        if all(isinstance(x, (list, tuple)) for x in ans):
            max_cols = max(len(x) for x in ans)
            header = [f"col{i+1}" for i in range(max_cols)]
            rows: List[List[str]] = []
            for row in ans:
                row_cells = [normalize_cell(x) for x in row]
                # pad shorter rows
                row_cells += [""] * (max_cols - len(row_cells))
                rows.append(row_cells)
            return header, rows

        # mixed list -> store each element as a JSON-ish string in one column
        return ["answer"], [[normalize_cell(x)] for x in ans]

    # Case 3: dict/other object -> one row, one column JSON
    return ["answer"], [[normalize_cell(ans)]]

def write_gold_csv(out_dir: str, example_id: str, ans: Any) -> None:
    ensure_dir(out_dir)
    header, rows = answer_to_rows(ans)
    out_path = os.path.join(out_dir, f"{example_id}.csv")
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)      # evaluator will skip this line
        w.writerows(rows)

def generate_gold_csvs(
    gold_answers: List[Any],
    out_dir: str,
    example_ids: Union[None, List[str]] = None,
    id_prefix: str = "local_BIRD_",
) -> None:
    """
    gold_answers: list of answers (one per example)
    example_ids: optional list of filenames (without .csv), same length as gold_answers
    If not provided, ids will be id_prefix + zero-padded index (0000, 0001, ...)
    """
    if example_ids is not None and len(example_ids) != len(gold_answers):
        raise ValueError("example_ids length must match gold_answers length")

    for i, ans in enumerate(gold_answers):
        ex_id = example_ids[i] if example_ids is not None else f"{id_prefix}{i:04d}"
        write_gold_csv(out_dir, ex_id, ans)

if __name__ == "__main__":
    # ==== Put your gold answers here ====
    gold_answers = [
        "Tottenham Hotspur",
        "FC Barcelona",
        402524570,
        "Circuito da Boavista / Pescara Circuit",
        "Valencia Street Circuit",
        "San Joaquin",
        "Brazilian",
        ['What do you call an average that does not include outliers?',
         'Correcting for outliers in a running average',
         'Famous statistician quotes',
         'What is a good algorithm for estimating the median of a huge read-once data set?',
         "Why isn't RANSAC most widely used in statistics?"],
        "Willem II",
        "São Paulo",
        "Switzerland Super League",
        50,
        "Ferrari",
        ['Australian Grand Prix', 'Monaco Grand Prix', 'European Grand Prix',
         'Singapore Grand Prix', 'Korean Grand Prix', 'Abu Dhabi Grand Prix'],
        244742,
        71,
        "K-5",
        "Hans Vonk",
        866,
        2,
        3028,
        "04:00",
        "Jeromy Anglim",
        "* ~(1003, 2000)",
        3,
        "* ~(3900, 5000)",
        0,
        "None",
        "None",
        ['TR012', 'TR017', 'TR021', 'TR022', 'TR024', 'TR035', 'TR059', 'TR060', 'TR096', 'TR112', 'TR114', 'TR120', 'TR121', 'TR122', 'TR123', 'TR124', 'TR125', 'TR133', 'TR135', 'TR147', 'TR159', 'TR171', 'TR184', 'TR191', 'TR192', 'TR212', 'TR223', 'TR235', 'TR247', 'TR284', 'TR314', 'TR336', 'TR354', 'TR370', 'TR373', 'TR406', 'TR427', 'TR431', 'TR438', 'TR439', 'TR445', 'TR446', 'TR455', 'TR484'],
        ['TR000', 'TR001', 'TR006', 'TR019', 'TR020', 'TR028', 'TR029', 'TR039', 'TR041', 'TR047', 'TR049', 'TR053', 'TR054', 'TR055', 'TR058', 'TR063', 'TR072', 'TR076', 'TR080', 'TR081', 'TR084', 'TR085', 'TR086', 'TR089', 'TR092', 'TR093', 'TR094', 'TR095', 'TR099', 'TR100', 'TR105', 'TR111', 'TR115', 'TR118', 'TR127', 'TR128', 'TR130', 'TR140', 'TR142', 'TR144', 'TR149', 'TR153', 'TR154', 'TR155', 'TR160', 'TR162', 'TR164', 'TR181', 'TR186', 'TR190', 'TR193', 'TR196', 'TR205', 'TR206', 'TR207', 'TR209', 'TR210', 'TR216', 'TR217', 'TR222', 'TR225', 'TR226', 'TR234', 'TR238', 'TR245', 'TR248', 'TR253', 'TR257', 'TR259', 'TR266', 'TR267', 'TR269', 'TR278', 'TR285', 'TR287', 'TR289', 'TR291', 'TR298', 'TR299', 'TR300', 'TR304', 'TR306', 'TR308', 'TR309', 'TR311', 'TR313', 'TR316', 'TR319', 'TR321', 'TR323', 'TR328', 'TR329', 'TR331', 'TR332', 'TR334', 'TR339', 'TR341', 'TR342', 'TR347', 'TR350', 'TR351', 'TR358', 'TR359', 'TR360', 'TR361', 'TR362', 'TR363', 'TR366', 'TR368', 'TR369', 'TR372', 'TR374', 'TR382', 'TR383', 'TR384', 'TR386', 'TR388', 'TR390', 'TR391', 'TR397', 'TR398', 'TR400', 'TR402', 'TR405', 'TR407', 'TR409', 'TR414', 'TR416', 'TR422', 'TR423', 'TR430', 'TR436', 'TR448', 'TR450', 'TR452', 'TR456', 'TR457', 'TR458', 'TR463', 'TR465', 'TR466', 'TR467', 'TR470', 'TR475', 'TR482', 'TR483', 'TR486', 'TR487', 'TR491', 'TR494', 'TR496', 'TR499'],
        1,
        "bromo",
        13.02,
        373,
        377,
        ['R. Roger Rowe Elementary', 'R. Roger Rowe Middle', 'North Coast Alternative High',
         'Carlsbad Seaside Academy', 'San Pasqual Academy'],
    ]

    # Output directory where gold CSVs will be written
    out_dir = "./bird_gold_result"

    # If you have real instance_ids, pass them here; otherwise it will make local_BIRD_0000, ...
    example_ids = None
    example_ids = ["local-agg-1", "local-agg-2", "local-agg-3", "local-agg-4", "local-agg-5","local-sort-1", "local-sort-2","local-sort-3","local-sort-4","local-sort-5", "local-nc-1", "local-nc-2", "local-nc-3", "local-nc-4", "local-nc-5", "local-pred-1", "local-pred-2", "local-pred-3", "local-pred-4", "local-pred-5", "local-pred-6", "local-ct-1", "local-ct-2", "local-ct-3", "local-ct-4", "local-ct-5", "local-ct-6", "local-agg-6", "local-ct-7", "local-nc-6", "local-nc-7", "local-nc-8", "local-agg-7", "local-nc-9", "local-pred-7", "local-pred-8", "local-sort-6"]
    # example_ids = ["local_BIRD_0001", "local_BIRD_0002", ...]

    generate_gold_csvs(gold_answers, out_dir, example_ids=example_ids)
    print(f"Wrote {len(gold_answers)} gold CSVs to {out_dir}")
