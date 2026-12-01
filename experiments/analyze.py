"""Обработка протокола опытов: калибровка beta и mu по данным эксперимента.

Читает experiments/protocol.csv, находит границу R/t между «успех» и «отказ»
(оценка BETA) и границу H между успехом и отказом при заданном R (оценка
FRICTION_LIMIT * mu). Запускается:  python experiments/analyze.py
"""
import csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(HERE, "protocol.csv")

def load_rows():
    with open(CSV_PATH, encoding="utf-8") as f:
        return list(csv.DictReader(f))

def main():
    try:
        rows = load_rows()
    except FileNotFoundError:
        print(f"Нет файла {CSV_PATH}. Заполните протокол опытов по шаблону.")
        sys.exit(1)
    if not rows or not any(r.get("result") for r in rows):
        print("Протокол пуст. Заполните столбец result (success / fail).")
        sys.exit(1)

    print(f"Строк с данными: {sum(1 for r in rows if r.get('result'))}")
    print("-" * 60)
    for r in rows:
        if not r.get("result"):
            continue
        try:
            R, H, t, mu = float(r["R"]), float(r["H"]), float(r["t"] or 0), float(r["mu"] or 0)
        except ValueError:
            continue
        Rt = R / t if t > 0 else float("inf")
        print(f"  R={R:5.1f}  H={H:6.1f}  t={t*10 if t else 0:5.2f} мм  "
              f"R/t={Rt if Rt != float('inf') else 'inf':>7}  "
              f"result={r['result']:8s}  note={r.get('note', '')}")

    # Оценка beta: min(R/t) среди успешных, max(R/t) среди отказов (грубая вилка)
    ok_Rt = [float(r["R"]) / float(r["t"]) for r in rows
             if r.get("result") == "success" and r.get("t")]
    fail_Rt = [float(r["R"]) / float(r["t"]) for r in rows
               if r.get("result") == "fail" and r.get("t")]
    if ok_Rt:
        print(f"\nbeta <= min(R/t при успехе) = {min(ok_Rt):.1f}")
    if fail_Rt:
        print(f"beta >= max(R/t при отказе) = {max(fail_Rt):.1f}")

if __name__ == "__main__":
    main()
