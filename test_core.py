"""Простые тесты ядра модели. Запуск: python -m pytest test_core.py -q или python test_core.py"""
from makarony.core import Cylinder, check, SMOOTH_THRESHOLD

def test_ideal_sheet_always_inverts():
    assert check(Cylinder(R=1, H=100, t=0, mu=0)).invertible

def test_smooth_threshold_exact():
    # R/H = 1/2 ровно: D = H — граничный случай (гладкая модель, без складок)
    v = check(Cylinder(R=1, H=2, t=0, mu=0), allow_folds=False)
    assert v.invertible
    v = check(Cylinder(R=1, H=2.01, t=0, mu=0), allow_folds=False)
    assert not v.invertible

def test_thick_cardboard_fails_on_fold():
    # R/t = 2.5 < beta = 4: складка не умещается в сечении
    v = check(Cylinder(R=0.1, H=10, t=0.04, mu=0.35))
    assert not v.invertible
    assert any("r_min" in f for f in v.failed_conditions)

def test_friction_limits_height():
    v = check(Cylinder(R=4, H=100, t=0.01, mu=0.5))
    assert not v.invertible
    assert any("трение" in f for f in v.failed_conditions)

if __name__ == "__main__":
    test_ideal_sheet_always_inverts()
    test_smooth_threshold_exact()
    test_thick_cardboard_fails_on_fold()
    test_friction_limits_height()
    print("Все тесты пройдены.")
