#!/usr/bin/env python3
"""CLI-калькулятор выворачивания цилиндра.

Примеры:
    python cli.py --R 4 --H 10 --material paper
    python cli.py --R 4 --H 10 --t 0.01 --mu 0.3
    python cli.py --R 4 --H 10 --t 0.01 --mu 0.3 --smooth-only
"""
import argparse, sys
from makarony.core import Cylinder, check, materials_table

MATS = {m["name"].lower(): m for m in materials_table()}
ALIASES = {
    "paper": "Писчая бумага", "бумага": "Писчая бумага",
    "cardboard": "Картон (упаковочный)", "картон": "Картон (упаковочный)",
    "foil": "Фольга алюминиевая", "фольга": "Фольга алюминиевая",
    "film": "ПЭ-плёнка", "плёнка": "ПЭ-плёнка",
    "toilet": "Туалетная бумага (2 слоя)", "ватман": "Ватман",
}

def main():
    p = argparse.ArgumentParser(description="Вывернётся ли цилиндр наизнанку?")
    p.add_argument("--R", type=float, required=True, help="радиус, см")
    p.add_argument("--H", type=float, required=True, help="высота, см")
    p.add_argument("--material", type=str, help="материал: paper/картон/фольга/плёнка/ватман")
    p.add_argument("--t", type=float, default=None, help="толщина, см (переопределяет материал)")
    p.add_argument("--mu", type=float, default=None, help="коэффициент трения (переопределяет материал)")
    p.add_argument("--smooth-only", action="store_true",
                   help="гладкая изометрия без складок (строгая модель Халперна-Уивера)")
    args = p.parse_args()

    t, mu, name = 0.0, 0.0, "ideal"
    if args.material:
        key = args.material.lower()
        key = ALIASES.get(key, key).lower()
        if key not in MATS:
            print(f"Неизвестный материал '{args.material}'. Доступны: " +
                  ", ".join(m["name"] for m in materials_table()))
            sys.exit(2)
        m_ = MATS[key]; t, mu, name = m_["t"], m_["mu"], m_["name"]
    if args.t is not None: t = args.t
    if args.mu is not None: mu = args.mu

    c = Cylinder(R=args.R, H=args.H, t=t, mu=mu, material=name)
    v = check(c, allow_folds=not args.smooth_only)

    print("=" * 56)
    print(f"Цилиндр: R = {c.R} см, H = {c.H} см" +
          (f", материал: {name} (t = {t} см, mu = {mu})" if t or mu else ", идеальный лист"))
    print(f"Режим:      {v.regime}")
    print(f"Вердикт:    {'ВЫВОРАЧИВАЕТСЯ' if v.invertible else 'НЕ выворачивается'}")
    for k, val in v.details.items():
        val_s = f"{val:.2f}" if val != float("inf") else "inf"
        print(f"  {k:>18}: {val_s}")
    print("-" * 56)
    print(v.explanation)
    sys.exit(0 if v.invertible else 1)

if __name__ == "__main__":
    main()
