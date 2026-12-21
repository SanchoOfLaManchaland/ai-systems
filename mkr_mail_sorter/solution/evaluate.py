"""Заповніть true_category у result.csv, потім: python evaluate.py result.csv"""
import csv, io, sys

with open(sys.argv[1], encoding="utf-8-sig", newline="") as f:
    text = f.read()
delim = ";" if ";" in text.split("\n")[0] else ","
rows = [r for r in csv.DictReader(io.StringIO(text), delimiter=delim) if (r["true_category"] or "").strip()]
if not rows:
    sys.exit("Колонка true_category порожня")
truth = [r["true_category"].strip().lower() for r in rows]
ok = sum(r["category"] == t for r, t in zip(rows, truth))
missed = sum(t == "терміново" and r["category"] not in ("терміново", "перевірити") for r, t in zip(rows, truth))
print(f"Точність: {ok}/{len(rows)} = {ok / len(rows):.0%}")
print(f"Пропущені термінові: {missed} із {truth.count('терміново')}")
print(f"На ручну перевірку: {sum(r['category'] == 'перевірити' for r in rows)}")
