"""Páginas de MEDIR, ANALIZAR, MEJORAR (pre / post) y CONTROLAR.

Las secciones marcadas como pendientes se llenan conforme el equipo entregue sus archivos.
"""
from __future__ import annotations

import json

import pandas as pd
import streamlit as st

import pag_post
from ui import (AMBAR_MARCA, AQUA, BIEN, MAL, MARINO, NARANJA_MARCA, RAIZ, VINO, chips, e, ficha, kgrid, kpi, lista,
                mini_hero, pendiente, seccion, secciones, tabla)


def _charter() -> dict:
    try:
        d = json.loads((RAIZ / "fases" / "definir.json").read_text(encoding="utf-8"))
        return {s["titulo"]: s for s in d["charter"]["complemento"]}
    except Exception:  # noqa: BLE001
        return {}


# ---------------------------------------------------------------------------- MEDIR
OPC_MEDIR = ["📏 Línea base", "🔬 Sistema de medición (Gage R&R)", "📐 Capacidad del proceso", "⏱️ Estudio de tiempos"]


def medir():
    mini_hero("Fase 2 · Medir", "¿Qué tan bien medimos y cómo está el proceso hoy?",
              "Validamos los instrumentos de medición y establecemos la línea base del proceso antes de mejorar.")
    SEC = secciones("medir", OPC_MEDIR)
    comp = _charter()
    if SEC == OPC_MEDIR[0]:
        kgrid(kpi("Lead time (VSM)", "9.73", "días", "El Charter registra 9.16 días", None, AMBAR_MARCA),
              kpi("TVA", "3,060.94", "s", "Tiempo de valor agregado", None, MARINO),
              kpi("Cuello de botella", "E5", "", "691.86 s vs takt 540 s", ("alerta", "128 % del takt"), MAL),
              kpi("Defectos del proceso", "708,997.5", "PPM", "Ciclos > 540 s (largo plazo)", ("alerta", "Meta: 3.4 PPM"), VINO),
              kpi("Capacidad (largo plazo)", "−0.13", "Ppk", "Pp 0.19 · clase 4 (< 0.67)", ("alerta", "Meta ≥ 1.33"), NARANJA_MARCA))
        f = comp.get("Línea base", {}).get("filas", [])
        if f:
            seccion("Línea base registrada en el Project Charter")
            tabla(pd.DataFrame(f[1:], columns=f[0]), "Medir", "Línea base")
        pendiente("Detalle de la fase Medir", ["Reporte de línea base con gráficas (capacidad del proceso completo)",
                                               "Estudios Gage R&R (flexómetro, cámara, báscula)", "Estudio de tiempos"])
    elif SEC == OPC_MEDIR[1]:
        st.markdown(ficha("Resumen del Charter", e("Flexómetro: %GRR 0.79 %, nc 179 · Cámara: %GRR 0.0 % · Báscula: nc 17"),
                          MARINO, "🔬"), unsafe_allow_html=True)
        pendiente("Estudios Gage R&R", ["Tablas ANOVA y %GRR de cada instrumento", "Gráficas de Minitab (componentes de "
                                        "variación, R por operador, X̄ por operador, interacción)", "Conclusión de aceptación"])
    elif SEC == OPC_MEDIR[2]:
        pendiente("Capacidad del proceso", ["Análisis de capacidad del proceso completo (Pp, Ppk, PPM)", "Histogramas y "
                                            "pruebas de normalidad", "Especificaciones usadas (LIE/LSE)"])
    else:
        pendiente("Estudio de tiempos", ["Tiempos observados y normales por estación", "Calificación Westinghouse",
                                         "Tiempo estándar y suplementos"])


# ---------------------------------------------------------------------------- ANALIZAR
OPC_ANALIZAR = ["🐟 Causa raíz", "🎯 X vitales", "📊 Estadística (DCA)", "🔥 Correlación y clúster", "📈 Regresión (RLM)",
                "🧭 PCA", "📉 Pareto", "⚠️ AMEF"]


def analizar():
    mini_hero("Fase 3 · Analizar", "¿Por qué no cumplimos? Causas raíz y X vitales",
              "Identificamos, con evidencia estadística, qué factores (X) explican el comportamiento de nuestras respuestas (Y).")
    SEC = secciones("analizar", OPC_ANALIZAR)
    esperado = {
        OPC_ANALIZAR[0]: ["Diagramas de Ishikawa por Y", "Matriz causa-efecto / X potenciales"],
        OPC_ANALIZAR[1]: ["Matriz X vitales vs Y1, Y2 y Y3", "Regresiones de Minitab por Y"],
        OPC_ANALIZAR[2]: ["Diseños completamente al azar (ANOVA de un factor)", "Pruebas de supuestos"],
        OPC_ANALIZAR[3]: ["Data frame, mapa de calor y clúster (sección 3.10–3.11 del informe)"],
        OPC_ANALIZAR[4]: ["Regresión lineal múltiple (sección 3.12)"],
        OPC_ANALIZAR[5]: ["Análisis de componentes principales (sección 3.13)"],
        OPC_ANALIZAR[6]: ["Diagrama de Pareto (sección 3.14)"],
        OPC_ANALIZAR[7]: ["AMEF de producto y de proceso (AIAG-VDA 2019)"],
    }
    pendiente(SEC, esperado[SEC])


# ---------------------------------------------------------------------------- MEJORAR
OPC_MEJORAR = ["🛠️ Pre producción", "🏭 Post producción (semana con mejoras · en vivo)"]
OPC_PRE = ["🧪 Diseño de experimentos", "⚖️ Rebalanceo de línea", "🗂️ Kanban y supermercado", "🧹 5S y gestión visual",
           "📘 Manual visual", "🧍 Ergonomía"]


def mejorar():
    mini_hero("Fase 4 · Mejorar", "Lo que cambiamos y lo que logramos",
              "Pre producción: mejoras diseñadas antes de producir. Post producción: resultados de la semana de producción "
              "con las mejoras implementadas, leídos en vivo del Google Sheet.")
    SEC = secciones("mejorar", OPC_MEJORAR)
    if SEC == OPC_MEJORAR[0]:
        sub = secciones("pre", OPC_PRE)
        if sub == OPC_PRE[1]:
            st.markdown(ficha("Decisión de rebalanceo", lista([
                "De 6 estaciones + kitting a 3 estaciones de ensamble lineales (E1 → E2 → E3) + E4 de inspección, pruebas y empaque.",
                "Nuevo takt time: 360 s por carrito.",
                "E1: Partes 4, 5 y 7 · E2: Partes 2, 1, 6, Ensamble 2 y Ensamble A · E3: Parte 3, Ensamble 1, Ensamble B e Hilo."]),
                MARINO, "⚖️"), unsafe_allow_html=True)
        elif sub == OPC_PRE[2]:
            st.markdown(ficha("Kanban", lista(["Kanban por kit (1 kit = 1 carrito).",
                                               "Supermercado de Parte 7 en la Estación 2: la Parte 7 del ciclo n abastece el ciclo n+1."]),
                              NARANJA_MARCA, "🗂️"), unsafe_allow_html=True)
        elif sub == OPC_PRE[3]:
            st.markdown(ficha("5S y gestión visual", lista([
                "Kitting por colores de estación (E1 verde, E2 amarilla, E4 azul).",
                "Delimitación de la línea con cinta amarilla en el piso.", "Tableros y KPI visibles en la línea."]),
                AQUA, "🧹"), unsafe_allow_html=True)
        pendiente(sub, {
            OPC_PRE[0]: ["Diseño factorial fraccionado 2^(5-1) sobre Y1 (Minitab)", "ANOVA, efectos y optimización"],
            OPC_PRE[1]: ["Estudio de balanceo (tiempos por elemento, gráfica de carga vs takt)"],
            OPC_PRE[2]: ["Cálculo del kanban / supermercado", "Tarjetas y flujo"],
            OPC_PRE[3]: ["Evidencia de 5S (antes / después)", "Auditoría 5S"],
            OPC_PRE[4]: ["Hojas por estación con vistas explosionadas"],
            OPC_PRE[5]: ["Propuesta de intervención ergonómica"],
        }[sub])
    else:
        pag_post.render()


# ---------------------------------------------------------------------------- CONTROLAR
OPC_CONTROLAR = ["🛡️ Plan de control", "📋 Auditoría del proceso", "📈 Control estadístico"]


def controlar():
    mini_hero("Fase 5 · Controlar", "Cómo sostenemos la mejora",
              "Plan de control y auditoría del proceso conforme a ISO 9001:2015 e ISO 19011:2018.")
    SEC = secciones("controlar", OPC_CONTROLAR)
    pendiente(SEC, {
        OPC_CONTROLAR[0]: ["Plan de control (característica, especificación, método, frecuencia, responsable, reacción)"],
        OPC_CONTROLAR[1]: ["Análisis del contexto", "Plan de auditoría", "Lista de verificación y hallazgos"],
        OPC_CONTROLAR[2]: ["Gráficos de control de las CTQ's después de la mejora"],
    }[SEC])
