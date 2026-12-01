"""
makarony.core — модель выворачивания цилиндра наизнанку.

Исследовательская работа «Макароны наизнанку» (конкурс «Ход мысли», 2026).

Модель разделяет три режима деформации:

1. Идеальный лист нулевой толщины, складки разрешены:
   выворачивается любой цилиндр — критической точки нет.
2. Гладкая изометрия без складок и самопересечений (Халперн–Уивер, 1977):
   выворачивается тогда и только тогда, когда D >= H, т.е. R/H >= 1/2;
   без самопересечений — гарантированно при R/H > (pi+2)/(2*pi).
3. Реальный материал толщины t с коэффициентом трения mu:
   выворачивание возможно, когда выполнены ТРИ условия одновременно:

   (1) складка умещается в сечении:  R >= r_min ~ beta * t
   (2) трение не съедает запас:      H <~ 7 / mu   (эмпирический предел
       длины протаскивания: сила трения растёт как exp(mu*phi))
   (3) гладкий порог геометрии:      R/H >= 1/2
"""

from dataclasses import dataclass
from typing import Dict, List
import math

# --- Константы модели (калибруются по серии опытов "Б", см. protocol.csv) ---
BETA = 4.0          # r_min ~ beta * t: минимальный радиус изгиба в толщинах листа
FRICTION_LIMIT = 7.0  # H_max ~ 7 / mu — эмпирическая константа протаскивания
SMOOTH_THRESHOLD = 0.5            # R/H для гладкой изометрии (D = H, Halpern-Weaver)
SMOOTH_NO_SELF_CROSS = (math.pi + 2) / (2 * math.pi)  # ~0.818 без самопересечений


@dataclass
class Cylinder:
    R: float  # радиус, см
    H: float  # высота, см
    t: float = 0.0   # толщина материала, см (0 = идеальный лист)
    mu: float = 0.0  # коэффициент трения (0 = без трения)
    material: str = "ideal"


@dataclass
class Verdict:
    invertible: bool
    regime: str                 # human-readable режим
    failed_conditions: List[str]
    details: Dict[str, float]
    explanation: str


def check(c: Cylinder, allow_folds: bool = True) -> Verdict:
    """Проверяет, выворачивается ли цилиндр c в выбранной модели."""
    details = {
        "R/H": c.R / c.H if c.H > 0 else float("inf"),
        "R/t": c.R / c.t if c.t > 0 else float("inf"),
        "H_limit_friction": FRICTION_LIMIT / c.mu if c.mu > 0 else float("inf"),
    }
    failed = []

    if allow_folds and c.t == 0:
        return Verdict(
            invertible=True,
            regime="Идеальный лист, складки разрешены",
            failed_conditions=[],
            details=details,
            explanation=(
                "Лист нулевой толщины выворачивается всегда: складка сгиба "
                "умещается в бесконечно тонкий слой, гауссова кривизна "
                "сохраняется (K = 0 всюду). Критической точки нет."
            ),
        )

    # Условие 1: складка умещается в сечении
    r_min = BETA * c.t
    details["r_min"] = r_min
    ok1 = c.R >= r_min
    if not ok1:
        failed.append(
            f"R < r_min = {r_min:.2f} см: складка не умещается в сечении "
            f"(R/t = {details['R/t']:.1f} < beta = {BETA})"
        )

    # Условие 2: трение
    ok2 = True
    if c.mu > 0:
        h_lim = FRICTION_LIMIT / c.mu
        details["H_limit_friction"] = h_lim
        ok2 = c.H <= h_lim
        if not ok2:
            failed.append(
                f"H = {c.H} см > H_max = {h_lim:.1f} см: трение (mu = {c.mu}) "
                f"не даёт протащить кромку через высоту трубы"
            )

    # Условие 3: гладкий порог Халперна–Уивера
    ok3 = c.R / c.H >= SMOOTH_THRESHOLD
    if not ok3:
        failed.append(
            f"R/H = {details['R/H']:.2f} < 1/2: нарушен гладкий порог D = H "
            f"(Halpern-Weaver, 1977)"
        )

    if ok1 and ok2 and ok3:
        explanation = "Все три условия выполнены — выворачивание возможно."
        if allow_folds:
            explanation += (
                " Складка умещается, трение не критично, гладкий порог соблюдён."
            )
    else:
        explanation = "Выворачивание в этой модели невозможно. Причины: " + "; ".join(failed)

    return Verdict(
        invertible=ok1 and ok2 and ok3,
        regime="Реальный материал (три условия)" if allow_folds else "Гладкая изометрия",
        failed_conditions=failed,
        details=details,
        explanation=explanation,
    )


def critical_height(c: Cylinder) -> float:
    """Максимальная высота H_max, при которой цилиндр ещё выворачивается."""
    limits = []
    if c.mu > 0:
        limits.append(FRICTION_LIMIT / c.mu)
    if c.t > 0:
        limits.append(2 * c.R)  # порог D = H => H_max = 2R
    return min(limits) if limits else float("inf")


def materials_table() -> List[Dict[str, float]]:
    """Справочник материалов: толщина и типичный коэффициент трения по бумаге."""
    return [
        {"name": "Писчая бумага",  "t": 0.010, "mu": 0.30},
        {"name": "Туалетная бумага (2 слоя)", "t": 0.005, "mu": 0.30},
        {"name": "Ватман",         "t": 0.020, "mu": 0.30},
        {"name": "Картон (упаковочный)", "t": 0.040, "mu": 0.35},
        {"name": "Фольга алюминиевая", "t": 0.0015, "mu": 0.25},
        {"name": "ПЭ-плёнка",      "t": 0.0025, "mu": 0.40},
    ]
