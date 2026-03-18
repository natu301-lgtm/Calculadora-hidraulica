import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import fsolve

# Configuración de la página
st.set_page_config(page_title="Calculadora Hidráulica - Canal Circular", layout="centered")

st.title("🌊 Calculadora de Energía Específica")
st.markdown("### Sección Circular")

# --- BARRA LATERAL PARA ENTRADA DE DATOS ---
st.sidebar.header("Variables de Entrada")
d0 = st.sidebar.number_input("Diámetro (d0) [m]", value=1.0, step=0.1)
Q = st.sidebar.number_input("Caudal (Q) [m³/s]", value=2.2, step=0.1)
E_objetivo = st.sidebar.number_input("Energía para Profundidades Alternas (E) [m]", value=1.411, step=0.001)

g = 9.81

# --- FUNCIONES MATEMÁTICAS ---
def calcular_y_desde_theta(theta, d0):
    return (d0 / 2) * (1 - np.cos(theta / 2))

def calcular_area(theta, d0):
    return (d0**2 / 8) * (theta - np.sin(theta))

def ecuacion_energia(theta, d0, Q, E_obj):
    y = calcular_y_desde_theta(theta, d0)
    A = calcular_area(theta, d0)
    return y + (Q**2 / (2 * g * A**2)) - E_obj

# --- CÁLCULOS ---
if st.sidebar.button("Calcular Ejercicio"):
    # 1. Hallar yc (Condiciones Críticas)
    def ecuacion_critica(theta):
        A = calcular_area(theta, d0)
        T = d0 * np.sin(theta / 2)
        return (Q**2 * T) / (g * A**3) - 1

    theta_c = fsolve(ecuacion_critica, 3.0)[0]
    yc = calcular_y_desde_theta(theta_c, d0)
    Ac = calcular_area(theta_c, d0)
    Ec = yc + (Q**2 / (2 * g * Ac**2))

    # 2. Hallar Profundidades Alternas
    theta1 = fsolve(ecuacion_energia, 2.5, args=(d0, Q, E_objetivo))[0]
    y1 = calcular_y_desde_theta(theta1, d0)
    
    theta2 = fsolve(ecuacion_energia, 6.0, args=(d0, Q, E_objetivo))[0]
    y2 = calcular_y_desde_theta(theta2, d0)

    # --- MOSTRAR RESULTADOS ---
    col1, col2 = st.columns(2)
    with col1:
        st.success(f"**Tirante Crítico (yc):** {yc:.4f} m")
        st.info(f"**Energía Mínima (Ec):** {Ec:.4f} m")
    with col2:
        st.warning(f"**Tirante y1 (Super):** {y1:.4f} m")
        st.warning(f"**Tirante y2 (Sub):** {y2:.4f} m")

    # --- GENERAR LA GRÁFICA (CURVA EN C) ---
    st.markdown("### Curva de Energía Específica")
    
    # Generar puntos para la curva (evitando theta=0 y theta=2pi)
    thetas = np.linspace(0.5, 6.1, 200)
    y_vals = calcular_y_desde_theta(thetas, d0)
    A_vals = calcular_area(thetas, d0)
    E_vals = y_vals + (Q**2 / (2 * g * A_vals**2))

    fig, ax = plt.subplots(figsize=(8, 6))
    
    # Dibujar la curva principal (la C alargada)
    ax.plot(E_vals, y_vals, color='blue', linewidth=2, label='Curva de Energía')
    
    # Dibujar puntos clave
    ax.scatter([Ec], [yc], color='red', zorder=5, label='Punto Crítico')
    ax.scatter([E_objetivo, E_objetivo], [y1, y2], color='orange', zorder=5, label='Tirantes Alternos')
    
    # Línea vertical de la Energía objetivo
    ax.axvline(x=E_objetivo, color='gray', linestyle='--', alpha=0.6)
    
    # Formato de la gráfica
    ax.set_xlabel("Energía (E) [m]")
    ax.set_ylabel("Tirante (y) [m]")
    ax.set_xlim(Ec * 0.9, E_objetivo * 1.2)
    ax.set_ylim(0, d0 * 1.1)
    ax.grid(True, which='both', linestyle=':', alpha=0.5)
    ax.legend()
    
    st.pyplot(fig)
else:
    st.info("Presiona el botón 'Calcular Ejercicio' en la barra lateral para generar los resultados y la gráfica.")