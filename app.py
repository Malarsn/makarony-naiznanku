"""Интерактивный калькулятор «Макароны наизнанку».

Запуск:  streamlit run app.py
"""
import streamlit as st
from makarony.core import Cylinder, check, materials_table, critical_height
from makarony.plots import regime_map

st.set_page_config(page_title="Макароны наизнанку", page_icon="🍝", layout="wide")
st.title("🍝 Макароны наизнанку")
st.caption("Выворнётся ли цилиндр из бумаги? Интерактивная модель из исследовательской работы "
           "(конкурс «Ход мысли», 2026).")

col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("Параметры")
    mode = st.radio("Модель", ["Реальный материал (складки разрешены)",
                               "Гладкая изометрия (Халперн–Уивер, 1977)"],
                    horizontal=False)
    R = st.slider("Радиус R, см", 0.5, 10.0, 4.0, 0.1)
    H = st.slider("Высота H, см", 0.5, 60.0, 5.0, 0.5)

    mat_names = [m["name"] for m in materials_table()]
    use_material = st.checkbox("Задать материал из справочника", value=True)
    if use_material:
        name = st.selectbox("Материал", mat_names, index=0)
        m_ = next(m for m in materials_table() if m["name"] == name)
        t, mu = m_["t"], m_["mu"]
        st.write(f"Толщина t = **{t*10:.2f} мм**, трение mu = **{mu}**")
    else:
        t = st.number_input("Толщина t, см", 0.0, 0.2, 0.01, 0.001, format="%.3f")
        mu = st.number_input("Коэффициент трения mu", 0.0, 1.0, 0.3, 0.05)

    if not use_material:
        name = "custom"

with col2:
    c = Cylinder(R=R, H=H, t=t, mu=mu, material=name)
    v = check(c, allow_folds=("Реальный" in mode))

    if v.invertible:
        st.success(f"✅ {v.regime}: выворачивается")
    else:
        st.error(f"❌ {v.regime}: не выворачивается")

    st.info(v.explanation)

    h_max = critical_height(c)
    if h_max != float("inf"):
        st.write(f"**Максимальная высота для R = {R} см:** H_max ≈ {h_max:.1f} см")

    st.subheader("Карта режимов")
    regime_map("img/_tmp_map.png")
    st.image("img/_tmp_map.png", use_column_width=True)

    st.subheader("Как проверить руками")
    st.markdown(
        "1. Сверните лист в цилиндр на банке подходящего диаметра, шов закрепите скотчем.\n"
        "2. Протолкните верхнюю кромку внутрь и вниз.\n"
        "3. Сравните результат с предсказанием модели — запишите в протокол "
        "`experiments/protocol.csv` и получите свою калибровку beta и mu."
    )
