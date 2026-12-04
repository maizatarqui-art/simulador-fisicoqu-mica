import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import interp1d

st.set_page_config(page_title="Simulador Cu-Ag", layout="centered")
st.title("Simulador Diagrama de Fases Cu - Ag")

# 1. Curvas del diagrama
f_liq_cu = interp1d([0, 10, 20, 30, 40, 50, 60, 71.9], [1084.5, 1032, 988, 945, 905, 865, 825, 780], kind='quadratic')
inv_liq_cu = interp1d([780, 825, 865, 905, 945, 988, 1032, 1084.5], [71.9, 60, 50, 40, 30, 20, 10, 0], kind='quadratic')
f_liq_ag = interp1d([71.9, 80, 90, 100], [780, 830, 895, 961.93], kind='quadratic')
inv_liq_ag = interp1d([780, 830, 895, 961.93], [71.9, 80, 90, 100], kind='quadratic')
f_sol_cu = interp1d([0, 4, 7.9], [1084.5, 940, 780], kind='quadratic')
inv_sol_cu = interp1d([780, 940, 1084.5], [7.9, 4, 0], kind='quadratic')
f_sol_ag = interp1d([91.2, 96, 100], [780, 875, 961.93], kind='quadratic')
inv_sol_ag = interp1d([780, 875, 961.93], [91.2, 96, 100], kind='quadratic')
inv_solv_cu = interp1d([400, 500, 600, 700, 780], [1.0, 2.0, 3.5, 5.5, 7.9], kind='quadratic')
inv_solv_ag = interp1d([400, 500, 600, 700, 780], [99.0, 98.0, 96.3, 94.0, 91.2], kind='quadratic')

# 2. Barras deslizantes interactivas
col1, col2 = st.columns(2)
with col1:
    Ag = st.slider("Porcentaje en peso de Plata (% Ag)", 0.0, 100.0, 30.0, 0.5)
with col2:
    Temp = st.slider("Temperatura (°C)", 400.0, 1100.0, 900.0, 5.0)

# 3. Gráfica y cálculos
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(np.linspace(0, 71.9, 100), f_liq_cu(np.linspace(0, 71.9, 100)), 'k-', lw=1.8)
ax.plot(np.linspace(71.9, 100, 100), f_liq_ag(np.linspace(71.9, 100, 100)), 'k-', lw=1.8)
ax.plot(np.linspace(0, 7.9, 50), f_sol_cu(np.linspace(0, 7.9, 50)), 'k-', lw=1.8)
ax.plot(np.linspace(91.2, 100, 50), f_sol_ag(np.linspace(91.2, 100, 50)), 'k-', lw=1.8)
ax.plot([7.9, 91.2], [780, 780], 'k-', lw=1.8)
y_sv = np.linspace(400, 780, 50)
ax.plot(inv_solv_cu(y_sv), y_sv, 'k-', lw=1.8)
ax.plot(inv_solv_ag(y_sv), y_sv, 'k-', lw=1.8)

ax.text(58, 960, 'Líquido', fontsize=11, ha='center')
ax.text(3.8, 840, '(Cu)', fontsize=10, ha='center')
ax.text(96.2, 835, '(Ag)', fontsize=10, ha='center')
ax.plot([Ag], [Temp], 'ro', markersize=8, zorder=5)

if Temp >= 780:
    c_alpha = float(inv_sol_cu(Temp)) if Temp <= 1084.5 else 0.0
    c_beta = float(inv_sol_ag(Temp)) if Temp <= 961.93 else 100.0
    c_liq_izq = float(inv_liq_cu(Temp)) if Temp <= 1084.5 else 0.0
    c_liq_der = float(inv_liq_ag(Temp)) if Temp <= 961.93 else 100.0
    if (Ag <= 71.9 and Temp > f_liq_cu(Ag)) or (Ag > 71.9 and Temp > f_liq_ag(Ag)):
        res = f"**Fase:** LÍQUIDO (L) | 100% Líquido ({Ag:.1f}% Ag)"
    elif Ag < c_alpha and Temp <= 1084.5:
        res = f"**Fase:** Sólido (Cu) | 100% Fase (Cu) ({Ag:.1f}% Ag)"
    elif Ag > c_beta and Temp <= 961.93:
        res = f"**Fase:** Sólido (Ag) | 100% Fase (Ag) ({Ag:.1f}% Ag)"
    elif Ag <= 71.9:
        w_cu = ((c_liq_izq - Ag) / (c_liq_izq - c_alpha)) * 100
        ax.plot([c_alpha, c_liq_izq], [Temp, Temp], 'r--', lw=1.8)
        ax.plot([c_alpha, c_liq_izq], [Temp, Temp], 'bo', markersize=6)
        res = f"**Zona:** (Cu) + Líquido  \n• **Fase (Cu):** {w_cu:.1f}% (Comp: {c_alpha:.1f}% Ag)  \n• **Líquido:** {100-w_cu:.1f}% (Comp: {c_liq_izq:.1f}% Ag)"
    else:
        w_ag = ((Ag - c_liq_der) / (c_beta - c_liq_der)) * 100
        ax.plot([c_liq_der, c_beta], [Temp, Temp], 'r--', lw=1.8)
        ax.plot([c_liq_der, c_beta], [Temp, Temp], 'bo', markersize=6)
        res = f"**Zona:** Líquido + (Ag)  \n• **Líquido:** {100-w_ag:.1f}% (Comp: {c_liq_der:.1f}% Ag)  \n• **Fase (Ag):** {w_ag:.1f}% (Comp: {c_beta:.1f}% Ag)"
else:
    c_alpha = float(inv_solv_cu(Temp))
    c_beta = float(inv_solv_ag(Temp))
    if Ag <= c_alpha:
        res = f"**Fase:** Sólido (Cu) | 100% Fase (Cu) ({Ag:.1f}% Ag)"
    elif Ag >= c_beta:
        res = f"**Fase:** Sólido (Ag) | 100% Fase (Ag) ({Ag:.1f}% Ag)"
    else:
        w_cu = ((c_beta - Ag) / (c_beta - c_alpha)) * 100
        ax.plot([c_alpha, c_beta], [Temp, Temp], 'r--', lw=1.8)
        ax.plot([c_alpha, c_beta], [Temp, Temp], 'bo', markersize=6)
        res = f"**Zona:** (Cu) + (Ag)  \n• **Fase (Cu):** {w_cu:.1f}% (Comp: {c_alpha:.1f}% Ag)  \n• **Fase (Ag):** {100-w_cu:.1f}% (Comp: {c_beta:.1f}% Ag)"

ax.set_xlim(0, 100)
ax.set_ylim(400, 1100)
ax.grid(True, color='gray', linestyle='-', linewidth=0.5)
ax.set_xlabel('% en peso de Plata (Ag)', fontweight='bold')
ax.set_ylabel('Temperatura (°C)', fontweight='bold')

st.pyplot(fig)
st.info(res)
