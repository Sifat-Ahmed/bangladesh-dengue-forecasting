"""Data sanity checks for the vetted monthly series."""
from pathlib import Path
import csv
from collections import defaultdict

HERE = Path(__file__).resolve().parents[1]
DATA = HERE / "data" / "dengue_monthly_bangladesh_2019_2025_vetted.csv"

EXPECTED = {
    2019: 101354,
    2020: 1405,
    2021: 28429,
    2022: 62382,
    2023: 321179,
    2024: 101214,
    2025: 102861,
}

def main():
    totals = defaultdict(int)
    with DATA.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            totals[int(row["year"])] += int(row["admitted_cases"])

    print("year,monthly_sum,expected,match")
    for y in sorted(EXPECTED):
        print(f"{y},{totals[y]},{EXPECTED[y]},{totals[y] == EXPECTED[y]}")
        assert totals[y] == EXPECTED[y]

if __name__ == "__main__":
    main()
