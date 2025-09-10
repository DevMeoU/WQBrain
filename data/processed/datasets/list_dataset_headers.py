import csv
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent
csv_files = sorted(DATA_DIR.glob("*.csv"))

def sample_file(path: Path, n=3):
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.reader(f)
        try:
            header = next(reader)
        except StopIteration:
            return [], []
        rows = []
        for _ in range(n):
            try:
                rows.append(next(reader))
            except StopIteration:
                break
    return header, rows

if not csv_files:
    print("No CSV files found in", DATA_DIR)
else:
    for p in csv_files:
        header, rows = sample_file(p, n=3)
        print("="*80)
        print("File:", p.name)
        print("Columns:", header)
        print("Sample rows (first 3):")
        for r in rows:
            print(r)
    print("="*80)
    print("Done.")