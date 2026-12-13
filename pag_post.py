"""MEJORAR · POST PRODUCCIÓN — semana de producción con mejoras (Google Sheet en vivo)."""
from __future__ import annotations

import html
import re
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import datos
import procesamiento as pr
from ui import *  # noqa: F401,F403
from ui import FIGURAS, TABLAS

TITULO = "Mejorar · Semana con mejoras"
SUBTITULO = "Smart Motion Vehicle — Desempeño de la línea en la semana de producción con mejoras"
OPC = ['Resultados de la semana', 'Tiempos y desempeño', 'Producción y productividad', 'Defectos y calidad', 'Desperdicios y eficiencia', 'Datos', 'Exportar']


def render(SEC: str | None = None):
    """SEC = sección a mostrar (la elige la página Mejorar)."""
    BYTES, HORA, FUENTE, error = datos.obtener_bytes()
    if error:
        st.error(f"No pude leer el Google Sheet: {error}")
        st.info("Revisa tu internet o que el Sheet siga compartido con el enlace. "
                "Mientras tanto, puedes subir el Excel desde la barra lateral (Fuente de datos).")
        return
    base = datos.libro(BYTES)
    todos = sorted(int(x) for x in base["ops"]["Día"].dropna().unique())
    with st.expander("Parámetros del proceso y filtro por día", expanded=False):
        c1, c2, c3, c4 = st.columns([1, 1, 1, 1.6])
        TAKT = c1.number_input("Takt time (s)", min_value=1.0, value=float(pr.TAKT_S), step=10.0)
        DIST = c2.number_input("Distancia por transporte (cm)", min_value=0.0, value=float(pr.DIST_TRANSPORTE_CM),
                               step=5.0, help="Mesa ↔ rampa de pruebas (Estación 4)")
        PLAN = c3.number_input("Jornada planeada (min)", min_value=1.0, value=pr.JORNADA_PLAN_S / 60, step=5.0) * 60
        sel = c4.multiselect("Días a analizar", todos, default=todos, format_func=lambda d: f"Día {d}")
    sel = sorted(sel) or todos
    D, R, HALL = datos.procesar(BYTES, TAKT, DIST, PLAN, tuple(sel) if sel != todos else ())
    P = R["produccion"]
    CR = R["ciclo_resumen"].set_index("Estación")
    dias = sorted(R["jornadas"]["Día"].astype(int))
    f0, f1_ = R["jornadas"]["Fecha"].min(), R["jornadas"]["Fecha"].max()
    periodo = f"{f0:%d/%m/%Y} – {f1_:%d/%m/%Y}" if hasattr(f0, "strftime") else ""
    st.markdown(chips([f"{periodo}", f"{len(dias)} jornada(s) · {R['horas_total']:.2f} h reales",
                       f"Takt {TAKT:.0f} s", f"{FUENTE} · {HORA}"]
                      + ([f"Filtrado: días {', '.join(map(str, sel))}"] if sel != todos else [])),
                unsafe_allow_html=True)
    SEC = SEC or OPC[0]


    # =============================================================================
    # 0 · RESUMEN EJECUTIVO
    # =============================================================================
    if SEC == OPC[0]:
        cb = R["cuello_botella"]
        pct_conf = 100 * P["Conformes"] / P["Probadas"] if P["Probadas"] else np.nan
        va_pct = R["va_nva"].loc[R["va_nva"]["Clasificación"] == "VA", "%"].sum()
        lt_med = R["lead_time"]["Lead time (s)"].mean() / 60
        wip_fin = int(R["wip_dia"].iloc[-1]) if len(R["wip_dia"]) else 0
        kgrid(
            kpi("Carros terminados", P["Inspeccionadas (E4)"], "pz", f"Iniciados: {P['Iniciadas']} · probados: {P['Probadas']}", None, MARINO),
            kpi("Carros conformes", P["Conformes"], "pz", f"{f1(pct_conf)} % de los probados",
                ("ok", "Cumple") if pct_conf >= 95 else ("alerta", "Bajo la meta"), BIEN),
            kpi("Productividad", f1(R["productividad"], 2), "carros/h", f"Requerida por takt: {R['capacidad_takt']:.0f}/h",
                ("ok", "Al ritmo") if R["productividad"] >= R["capacidad_takt"] else ("alerta", "Bajo el takt"), NARANJA_MARCA),
            kpi("Cuello de botella", cb, "", f"Ciclo medio {f1(CR.loc[cb, 'Media'])} s vs takt {TAKT:.0f} s",
                (("ok" if CR.loc[cb, "% del takt"] <= 100 else "alerta"), f"{CR.loc[cb, '% del takt']:.0f} % del takt"),
                BIEN if CR.loc[cb, "% del takt"] <= 100 else MAL),
            kpi("Lead time promedio", f1(lt_med), "min", "Del inicio del carro a su salida de E4", None, AMBAR_MARCA),
            kpi("WIP al cierre", wip_fin, "pz", f"Día {dias[-1]} (registro en observaciones)", None, VINO),
            kpi("Scrap / no conforme", R["scrap"]["piezas"], "pz", f"{f1(R['scrap']['pct'])} % · programados a retrabajo",
                ("alerta", "Alto") if R["scrap"]["pct"] > 5 else ("ok", "Controlado"), MAL),
            kpi("Tiempo que agrega valor", f1(va_pct), "%", "VA = fabricación y ensambles", None, VA_C),
        )
        izq, der = st.columns([1.2, 1])

        def ciclo_vs_takt():
            r = R["ciclo_resumen"]
            fig = go.Figure(go.Bar(
                x=[NOM_EST[e].split(" · ")[0] for e in r["Estación"]], y=r["Media"],
                marker_color=[C_EST[e] for e in r["Estación"]], marker_line=dict(color="white", width=2),
                error_y=dict(type="data", array=r["Desv"], color="#8a8f99", thickness=1.5, width=6),
                text=[f"<b>{v:.0f} s</b>" for v in r["Media"]], textposition="inside", insidetextanchor="start",
                textfont=dict(color="white", size=14),
                hovertemplate="%{x}<br>Ciclo medio: %{y:.1f} s<extra></extra>"))
            linea_takt(fig, TAKT)
            estilo(fig, "Ciclo promedio por estación vs takt", 440, sub="Barra de error = ±1 desviación estándar")
            fig.update_yaxes(title="Segundos", range=[0, max(max(r["Media"] + r["Desv"]), TAKT) * 1.15])
            mostrar(fig, "Resumen", "Ciclo promedio por estación vs takt")

        with izq:
            seguro(ciclo_vs_takt)
        with der:
            st.markdown('<div class="seccion">💡 Hallazgos clave</div>', unsafe_allow_html=True)
            for ico, txt in HALL:
                st.markdown(f'<div class="hall">{ico} {txt}</div>', unsafe_allow_html=True)
            st.caption("Estos textos se reescriben solos cuando cambian los datos del Sheet.")

    # =============================================================================
    # 1 · TIEMPOS Y DESEMPEÑO DEL PROCESO
    # =============================================================================
    if SEC == OPC[1]:
        seccion("Tiempo de ciclo por estación (s)")
        tc = R["ciclo_resumen"].copy()
        tc.insert(0, "Nombre", tc["Estación"].map(NOM_EST))
        tabla(tc.round(2), "Tiempos y desempeño", "Tiempo de ciclo por estación")

        def caja_ciclos():
            fig = go.Figure()
            for e, g in R["ciclos"].groupby("Estación"):
                fig.add_trace(go.Box(y=g["Tiempo de ciclo (s)"], name=NOM_EST[e].split(" · ")[0], marker_color=C_EST[e],
                                     boxpoints="all", jitter=0.45, pointpos=0, boxmean=True, line=dict(width=2),
                                     marker=dict(size=6, opacity=.75, line=dict(color="white", width=1)),
                                     customdata=g["Ciclo"], hovertemplate="Carro %{customdata}<br>%{y:.1f} s<extra></extra>"))
            linea_takt(fig, TAKT)
            estilo(fig, "Distribución del tiempo de ciclo", 450, sub="Cada punto es un carro · línea punteada = media")
            fig.update_layout(showlegend=False)
            fig.update_yaxes(title="Segundos")
            mostrar(fig, "Tiempos y desempeño", "Distribución del tiempo de ciclo")

        def ciclo_por_carro():
            fig = go.Figure()
            for e, g in R["ciclos"].groupby("Estación"):
                g = g.sort_values("Ciclo")
                fig.add_trace(go.Scatter(x=g["Ciclo"], y=g["Tiempo de ciclo (s)"], mode="lines+markers",
                                         name=NOM_EST[e].split(" · ")[0], line=dict(color=C_EST[e], width=2),
                                         marker=dict(size=7, line=dict(color="white", width=1.5)),
                                         hovertemplate="Carro %{x}<br>%{y:.1f} s<extra>" + e + "</extra>"))
            linea_takt(fig, TAKT)
            estilo(fig, "Tiempo de ciclo por carro y estación", 450, sub="Línea roja = takt")
            fig.update_layout(legend=dict(orientation="h", y=-0.28, yanchor="top", x=0, xanchor="left"),
                              margin=dict(b=70))
            fig.update_xaxes(title="Número de carro (ciclo)", dtick=2)
            fig.update_yaxes(title="Segundos")
            mostrar(fig, "Tiempos y desempeño", "Tiempo de ciclo por carro")

        a, b = st.columns(2)
        with a:
            seguro(caja_ciclos)
        with b:
            seguro(ciclo_por_carro)

        seccion("Tiempo de fabricación y lead time")
        lt = R["lead_time"]
        tva_hoja = np.nan
        if "TVA" in D["metricas"].columns:
            tva_hoja = pd.to_numeric(D["metricas"]["TVA"], errors="coerce").sum()
        kgrid(
            kpi("Tiempo de fabricación por carro", f1(lt["Tiempo de fabricación (s)"].mean()), "s",
                "E3 (ensamble final) + E4 (inspección y empaque)", None, VA_C),
            kpi("Ritmo de salida", f1(R["ritmo_salida_s"]), "s / carro",
                f"≈ {f1(3600 / R['ritmo_salida_s'])} carros por hora de jornada", None, BIEN),
            kpi("Lead time medio", f1(lt["Lead time (s)"].mean() / 60, 2), "min",
                f"Mín {f1(lt['Lead time (s)'].min() / 60)} · Máx {f1(lt['Lead time (s)'].max() / 60)} min", None, AMBAR_MARCA),
            kpi("Lead time mediano", f1(lt["Lead time (s)"].median() / 60, 2), "min", "Menos sensible a extremos", None, MARINO),
            kpi("Carros que cruzan jornada", int(lt["Cruza jornada"].sum()), "pz", "Lead time medido solo en tiempo de turno",
                None, VINO),
        )

        def lead_time_carro():
            fig = go.Figure([
                go.Bar(x=lt["Código"], y=lt["Lead time (s)"] / 60, name="Lead time", marker_color=MARINO,
                       hovertemplate="%{x}<br>Lead time: %{y:.1f} min<extra></extra>"),
                go.Scatter(x=lt["Código"], y=lt["Tiempo de fabricación (s)"] / 60, mode="markers", name="Tiempo de fabricación",
                           marker=dict(symbol="diamond", size=10, color=NARANJA_MARCA, line=dict(color="white", width=1.5)),
                           hovertemplate="%{x}<br>Fabricación: %{y:.1f} min<extra></extra>"),
            ])
            estilo(fig, "Lead time y tiempo de fabricación por carro", 440)
            fig.update_yaxes(title="Minutos")
            fig.update_xaxes(tickangle=-60)
            mostrar(fig, "Tiempos y desempeño", "Lead time por carro")
        seguro(lead_time_carro)
        st.markdown('<div class="nota">ℹ️ <b>Fabricación</b> = tiempo del carro en E3 + E4. Sale un carro cada ~ritmo de salida '
                    'porque E4 empaca un carro mientras E3 arma el siguiente. <b>Lead time</b> = de la 1.ª operación a la '
                    'salida de E4, solo en tiempo de turno.</div>', unsafe_allow_html=True)
        tabla(lt.assign(**{"Lead time (min)": (lt["Lead time (s)"] / 60).round(2),
                           "Fabricación (min)": (lt["Tiempo de fabricación (s)"] / 60).round(2)}).round(2),
              "Tiempos y desempeño", "Lead time por carro", alto=260)

        seccion("Tiempo de espera, abastecimiento, inspección y empaque (s)")
        esp = R["esperas"]
        abast = esp[esp["Causa"].str.startswith("Abastecimiento")]
        ct4 = R["ct4"]
        reab = 0.0
        m = D["metricas"]
        if len(m.columns) and any("reabast" in pr.norm(c) for c in m.columns):
            col = [c for c in m.columns if "reabast" in pr.norm(c)][0]
            reab = pd.to_numeric(m[col], errors="coerce").sum()
        kgrid(
            kpi("Espera total (E1–E3)", f1(esp.loc[esp["Estación"] != "E4", "T. espera"].sum()), "s",
                f"{int((esp['Estación'] != 'E4').sum())} eventos", None, NVA_C),
            kpi("E4 esperando carros", f1(esp.loc[esp["Estación"] == "E4", "T. espera"].sum() / 60), "min",
                f"{int((esp['Estación'] == 'E4').sum())} eventos de inanición", None, MAL),
            kpi("Espera por abastecimiento", f1(abast["T. espera"].sum()), "s",
                f"{len(abast)} eventos · reabastecimiento de kit (Métricas Lean): {f1(reab)} s", None, AMBAR_MARCA),
            kpi("Inspección por carro", f1(ct4["Inspección (s)"].mean()), "s",
                "Pesado + colocado + láser + flexómetro", None, MARINO),
            kpi("Empaque por carro", f1(ct4.loc[ct4["Empacado"], "Empaque (s)"].mean()), "s",
                f"{int(ct4['Empacado'].sum())} carros empacados", None, C_EST["E3"]),
        )

        def esperas_causa():
            g = (esp.groupby("Causa").agg(n=("T. espera", "size"), s=("T. espera", "sum")).reset_index()
                 .sort_values("s"))
            fig = go.Figure(go.Bar(x=g["s"] / 60, y=g["Causa"], orientation="h", marker_color=NVA_C,
                                   text=[f"{n} eventos · {s / 60:.1f} min" for n, s in zip(g["n"], g["s"])],
                                   textposition="outside", cliponaxis=False,
                                   hovertemplate="%{y}<br>%{x:.2f} min<extra></extra>"))
            estilo(fig, "Tiempo de espera por causa", 360)
            fig.update_xaxes(title="Minutos", range=[0, (g["s"].max() / 60) * 2.1])
            mostrar(fig, "Tiempos y desempeño", "Esperas por causa")

        def e4_desglose():
            c = ct4.sort_values("Carro")
            fig = go.Figure()
            for col, colr, nom in [("Inspección (s)", "#1757ac", "Inspección"), ("Transporte (s)", "#f47230", "Transporte"),
                                   ("Empaque (s)", "#00b894", "Empaque")]:
                fig.add_trace(go.Bar(x=c["Código"], y=c[col], name=nom, marker_color=colr,
                                     marker_line=dict(color="white", width=1),
                                     hovertemplate="%{x}<br>" + nom + ": %{y:.1f} s<extra></extra>"))
            estilo(fig, "Estación 4: tiempo por carro", 360, sub="Inspección + transporte + empaque")
            fig.update_layout(barmode="stack")
            fig.update_yaxes(title="Segundos")
            fig.update_xaxes(tickangle=-60)
            mostrar(fig, "Tiempos y desempeño", "Desglose de la Estación 4")

        a, b = st.columns([1, 1.25])
        with a:
            seguro(esperas_causa)
        with b:
            seguro(e4_desglose)
        with st.expander("Ver el detalle de todas las esperas"):
            tabla(esp.round(2), "Tiempos y desempeño", "Detalle de esperas", alto=300)

        seccion("Paros programados y no programados")
        paros = R["paros"]
        pnp = paros[paros["Tipo de paro"] == "No programado"]
        jor = R["jornadas"].copy()
        kgrid(
            kpi("Paros no programados", len(pnp), "eventos", f"{f1(pnp['Duración (s)'].sum())} s medidos · "
                f"{int((~pnp['Medida']).sum())} sin medir", None, MAL),
            kpi("Paros programados", int((paros["Tipo de paro"] == "Programado").sum()), "eventos",
                "Cierre de cada jornada (fin de turno)", None, MARINO),
            kpi("Jornada real promedio", f1(jor["Duración real (s)"].mean() / 60), "min",
                f"Plan: {PLAN / 60:.0f} min por jornada", None, AMBAR_MARCA),
        )

        def jornadas_graf():
            fig = go.Figure(go.Bar(
                x=[f"Día {d}<br>{f:%d/%m}" if hasattr(f, "strftime") else f"Día {d}" for d, f in zip(jor["Día"], jor["Fecha"])],
                y=jor["Duración real (s)"] / 60, marker_color=MARINO,
                text=[f"<b>{v / 60:.0f} min</b>" for v in jor["Duración real (s)"]], textposition="inside",
                insidetextanchor="start", textfont=dict(color="white", size=13),
                hovertemplate="%{x}<br>%{y:.1f} min<extra></extra>"))
            fig.add_hline(y=PLAN / 60, line=dict(color=MAL, dash="dash", width=2), annotation_text=f"<b>Plan {PLAN / 60:.0f} min</b>",
                          annotation_position="top left", annotation_font=dict(color=MAL),
                          annotation_bgcolor="rgba(255,255,255,0.85)")
            estilo(fig, "Duración real de cada jornada", 380, sub="De la primera a la última marca de tiempo del día")
            fig.update_yaxes(title="Minutos", range=[0, max(jor["Duración real (s)"].max(), PLAN) / 60 * 1.2])
            mostrar(fig, "Tiempos y desempeño", "Duración de jornadas")

        a, b = st.columns([1, 1.2])
        with a:
            seguro(jornadas_graf)
        with b:
            pt = paros.assign(**{"Duración (s)": paros["Duración (s)"].round(1),
                                 "Ciclo": paros["Ciclo"].map(lambda c: "—" if pd.isna(c) else str(int(c)))})
            pt["Duración (s)"] = pt["Duración (s)"].map(lambda v: "—" if pd.isna(v) else f"{v:.1f}")
            pt.loc[~pt["Medida"] & (pt["Tipo de paro"] == "No programado"), "Duración (s)"] = "sin medir"
            tabla(pt[["Tipo de paro", "Estación", "Día", "Ciclo", "Duración (s)", "Causa detallada"]],
                  "Tiempos y desempeño", "Paros", alto=380)
        jt = jor.assign(Inicio=jor["Inicio"].map(pr.hhmm), Fin=jor["Fin"].map(pr.hhmm),
                        **{"Duración real (min)": (jor["Duración real (s)"] / 60).round(1)})
        tabla(jt[["Día", "Fecha", "Inicio", "Fin", "Duración real (min)", "Diferencia vs plan (min)"]].round(1),
              "Tiempos y desempeño", "Jornadas")

    # =============================================================================
    # 2 · PRODUCCIÓN Y PRODUCTIVIDAD
    # =============================================================================
    if SEC == OPC[2]:
        pdia = R["produccion_dia"]
        kgrid(
            kpi("Unidades iniciadas", P["Iniciadas"], "pz", "Carros con al menos una operación", None, MARINO),
            kpi("Unidades terminadas", P["Inspeccionadas (E4)"], "pz", f"Salieron de ensamble: {P['Terminadas (salen de E3)']}",
                None, C_EST["E1"]),
            kpi("Unidades conformes", P["Conformes"], "pz", f"De {P['Probadas']} probadas en rampa", None, BIEN),
            kpi("Productividad", f1(R["productividad"], 2), "carros/h", f"Conformes: {f1(R['productividad_conformes'], 2)} carros/h",
                None, NARANJA_MARCA),
            kpi("WIP máximo registrado", int(R["wip_dia"].max()) if len(R["wip_dia"]) else 0, "pz",
                "Según observaciones de cierre", None, VINO),
        )

        def embudo():
            etiquetas = ["Iniciadas", "Terminadas", "Probadas", "Conformes", "Empacadas (registro)"]
            valores = [P["Iniciadas"], P["Inspeccionadas (E4)"], P["Probadas"], P["Conformes"], P["Empacadas (registro)"]]
            fig = go.Figure(go.Funnel(y=etiquetas, x=valores, textinfo="value+percent initial",
                                      marker=dict(color=AZULES, line=dict(color="white", width=2)),
                                      connector=dict(line=dict(color="#d0d4dc", width=1))))
            estilo(fig, "Flujo de unidades en la semana", 380)
            mostrar(fig, "Producción y productividad", "Embudo de unidades")

        def produccion_diaria():
            fig = go.Figure([
                go.Bar(x=[f"Día {d}" for d in pdia["Día"]], y=pdia["Terminadas E3"], name="Terminadas", marker_color=MARINO,
                       text=pdia["Terminadas E3"], textposition="outside", cliponaxis=False),
                go.Bar(x=[f"Día {d}" for d in pdia["Día"]], y=pdia["Conformes"], name="Conformes", marker_color=NVA_C,
                       text=pdia["Conformes"], textposition="outside", cliponaxis=False),
            ])
            estilo(fig, "Unidades terminadas y conformes por día", 380)
            fig.update_yaxes(title="Carros")
            mostrar(fig, "Producción y productividad", "Producción por día")

        a, b = st.columns(2)
        with a:
            seguro(embudo)
        with b:
            seguro(produccion_diaria)

        seccion("Productividad (piezas/hora)")

        def productividad_dia():
            x = [f"Día {d}" for d in pdia["Día"]]
            fig = go.Figure([
                go.Scatter(x=x, y=pdia["Productividad (carros/h)"], name="Terminados/h", mode="lines+markers+text",
                           line=dict(color=MARINO, width=2.5), marker=dict(size=10, line=dict(color="white", width=2)),
                           text=[f"{v:.1f}" for v in pdia["Productividad (carros/h)"]], textposition="top center"),
                go.Scatter(x=x, y=pdia["Productividad conformes (carros/h)"], name="Conformes/h", mode="lines+markers+text",
                           line=dict(color=NVA_C, width=2.5), marker=dict(size=10, line=dict(color="white", width=2)),
                           text=[f"{v:.1f}" for v in pdia["Productividad conformes (carros/h)"]], textposition="bottom center"),
            ])
            fig.add_hline(y=R["capacidad_takt"], line=dict(color=MAL, dash="dash", width=2),
                          annotation_text=f"Requerido por takt: {R['capacidad_takt']:.0f} carros/h", annotation_font=dict(color=MAL))
            estilo(fig, "Productividad diaria", 400, sub="Con la duración real de cada jornada")
            fig.update_yaxes(title="Carros por hora", range=[0, max(R["capacidad_takt"], pdia["Productividad (carros/h)"].max()) * 1.25])
            mostrar(fig, "Producción y productividad", "Productividad diaria")

        def capacidad_estacion():
            pe = R["productividad_estacion"]
            x = [NOM_EST[e].split(" · ")[0] for e in pe["Estación"]]
            fig = go.Figure([
                go.Bar(x=x, y=pe["Capacidad teórica (carros/h)"], name="Capacidad (3600 / ciclo medio)", marker_color=MARINO,
                       text=[f"{v:.1f}" for v in pe["Capacidad teórica (carros/h)"]], textposition="outside", cliponaxis=False),
                go.Bar(x=x, y=pe["Productividad (carros/h)"], name="Producción real", marker_color=NVA_C,
                       text=[f"{v:.1f}" for v in pe["Productividad (carros/h)"]], textposition="outside", cliponaxis=False),
            ])
            fig.add_hline(y=R["capacidad_takt"], line=dict(color=MAL, dash="dash", width=2),
                          annotation_text="Requerido por takt", annotation_font=dict(color=MAL))
            estilo(fig, "Capacidad vs producción real", 400, sub="Carros por hora · capacidad = 3600 / ciclo medio")
            fig.update_yaxes(title="Carros por hora")
            mostrar(fig, "Producción y productividad", "Capacidad por estación")

        a, b = st.columns(2)
        with a:
            seguro(productividad_dia)
        with b:
            seguro(capacidad_estacion)
        tabla(pdia.drop(columns=["Duración real (s)"]).round(2), "Producción y productividad", "Producción y productividad por día")

        seccion("Inventario en proceso (WIP)")

        def wip_graf():
            w = R["wip_dia"]
            fig = go.Figure(go.Bar(x=[f"Día {d}" for d in w.index], y=w.values, marker_color=VINO,
                                   text=w.values, textposition="outside", cliponaxis=False,
                                   hovertemplate="%{x}<br>WIP: %{y} piezas<extra></extra>"))
            estilo(fig, "Piezas en proceso al cierre de cada jornada", 320)
            fig.update_yaxes(title="Piezas", range=[0, max(w.max(), 1) * 1.3])
            mostrar(fig, "Producción y productividad", "WIP por día")

        a, b = st.columns([1, 1.3])
        with a:
            seguro(wip_graf)
        with b:
            tabla(R["wip"], "Producción y productividad", "Registro de WIP")
            st.markdown('<div class="nota">ℹ️ WIP tomado de las observaciones «WIP:» (sin cantidad = 1 pieza).</div>',
                        unsafe_allow_html=True)

    # =============================================================================
    # 3 · DEFECTOS Y PÉRDIDAS DE CALIDAD
    # =============================================================================
    if SEC == OPC[3]:
        rt = R["retrabajo"]
        kgrid(
            kpi("Defectos de proceso", int(R["pareto_defectos"]["Frecuencia"].sum()), "casos",
                f"{len(R['pareto_defectos'])} tipos distintos", None, NVA_C),
            kpi("Scrap / no conformes", R["scrap"]["piezas"], "pz", f"{f1(R['scrap']['pct'])} % de los carros probados",
                ("alerta", "Programados a retrabajo"), MAL),
            kpi("Retrabajo de producto", rt["ejecutados"], "pz", f"{rt['programados']} programados · 0 ejecutados en la semana",
                ("neutro", f"Tiempo: {f1(rt['tiempo_programados_s'])} s"), AMBAR_MARCA),
            kpi("Retrabajos en proceso", rt["en_proceso"], "casos",
                f"{f1(rt['pct_en_proceso'])} % de los carros · {f1(rt['tiempo_en_proceso_s'])} s", None, VINO),
        )

        def pareto_defectos():
            t = R["pareto_defectos"]
            vit = (t["% acumulado"] - t["%"]) < 80
            fig = go.Figure([
                go.Bar(x=t["Tipo de defecto"], y=t["%"], name="% del total", marker_color=[MARINO if v else GRIS for v in vit],
                       customdata=t["Frecuencia"], text=t["Frecuencia"], textposition="outside", cliponaxis=False,
                       hovertemplate="%{x}<br>%{customdata} casos · %{y:.1f} %<extra></extra>"),
                go.Scatter(x=t["Tipo de defecto"], y=t["% acumulado"], name="% acumulado", mode="lines+markers",
                           line=dict(color=NARANJA_MARCA, width=2.5), marker=dict(size=8, line=dict(color="white", width=2)),
                           hovertemplate="%{x}<br>Acumulado %{y:.1f} %<extra></extra>"),
            ])
            fig.add_hline(y=80, line=dict(color=MAL, dash="dot", width=1.5), annotation_text="80 %",
                          annotation_font=dict(color=MAL))
            estilo(fig, "Pareto de defectos de proceso", 480, sub="Azul = pocos vitales (≈80 % de los casos)")
            fig.update_yaxes(title="Porcentaje (%)", range=[0, 108])
            fig.update_xaxes(tickangle=-30)
            mostrar(fig, "Defectos y calidad", "Pareto de defectos de proceso")

        def defectos_estacion():
            g = R["defectos"].groupby("Estación").size().reindex(["E1", "E2", "E3"], fill_value=0)
            fig = go.Figure(go.Bar(x=[NOM_EST[e] for e in g.index], y=g.values, marker_color=[C_EST[e] for e in g.index],
                                   text=g.values, textposition="outside", cliponaxis=False))
            estilo(fig, "Defectos de proceso por estación", 460)
            fig.update_yaxes(title="Casos", range=[0, max(g.max(), 1) * 1.25])
            mostrar(fig, "Defectos y calidad", "Defectos por estación")

        a, b = st.columns([1.6, 1])
        with a:
            seguro(pareto_defectos)
        with b:
            seguro(defectos_estacion)

        seccion("Calidad del producto terminado (rampa de pruebas)")

        def dispersion_pruebas():
            p = R["pruebas"]
            fig = go.Figure()
            fig.add_shape(type="rect", x0=pr.LEI_DIST, x1=pr.LES_DIST, y0=0, y1=pr.LIM_DESV, fillcolor=BIEN, opacity=.10,
                          line=dict(color=BIEN, width=1.5, dash="dot"))
            for ok, nom, col, sim in [(True, "Conforme", BIEN, "circle"), (False, "No conforme", MAL, "x")]:
                q = p[p["Cumple"] == ok]
                fig.add_trace(go.Scatter(x=q["Distancia (cm)"], y=q["Desviación (cm)"], mode="markers", name=nom,
                                         marker=dict(size=11, color=col, symbol=sim, line=dict(color="white", width=1.5)),
                                         customdata=q["Código"],
                                         hovertemplate="%{customdata}<br>Distancia %{x} cm<br>Desviación %{y} cm<extra></extra>"))
            fig.add_annotation(x=200, y=pr.LIM_DESV, text="Zona de especificación", showarrow=False, yshift=10,
                               font=dict(color="#006c10", size=11))
            estilo(fig, "Distancia vs desviación lateral por carro", 460, sub="CTQ: 200 ± 5 cm y desviación ≤ 5 cm · zona verde = cumple")
            fig.update_xaxes(title="Distancia recorrida (cm)")
            fig.update_yaxes(title="Desviación lateral (cm)")
            mostrar(fig, "Defectos y calidad", "Distancia vs desviación")

        def defectos_producto():
            t = R["defectos_producto"]
            fig = go.Figure(go.Bar(x=t["Frecuencia"], y=t["Defecto de producto"], orientation="h", marker_color=MAL,
                                   text=t["Frecuencia"], textposition="outside", cliponaxis=False))
            estilo(fig, "Defectos del producto terminado", 460)
            fig.update_xaxes(title="Carros", range=[0, max(t["Frecuencia"].max(), 1) * 1.3])
            mostrar(fig, "Defectos y calidad", "Defectos de producto")

        if not R["pruebas"].empty:
            a, b = st.columns([1.6, 1])
            with a:
                seguro(dispersion_pruebas)
            with b:
                seguro(defectos_producto)
            st.markdown(f'<div class="nota">🔎 Validación: la regla «195 ≤ distancia ≤ 205 cm y desviación ≤ 5 cm» reproduce la '
                        f'columna CUMPLE del Sheet en <b>{R.get("regla_cumple_coincide", 0)} de {len(R["pruebas"])}</b> carros.</div>',
                        unsafe_allow_html=True)

        with st.expander("Clasificación de defectos (para validar con el equipo)", expanded=False):
            tabla(R["defectos"].round(2), "Defectos y calidad", "Clasificación de defectos de proceso", alto=320)
            st.markdown("<div class='nota'>ℹ️ Las categorías salen de palabras clave en «Observaciones». Para cambiar una regla, "
                        "edita <code>REGLAS_DEFECTO</code> en <code>procesamiento.py</code>.</div>", unsafe_allow_html=True)
        with st.expander("Retrabajos registrados en proceso"):
            tabla(rt["detalle"].round(2), "Defectos y calidad", "Retrabajos en proceso")

    # =============================================================================
    # 4 · DESPERDICIOS Y EFICIENCIA DEL PROCESO
    # =============================================================================
    if SEC == OPC[4]:
        tr, mv = R["transportes"], R["movimientos"]
        seccion("Movimientos y transportes")
        kgrid(
            kpi("Transportes", tr["frecuencia"], "viajes", "Mesa ↔ rampa de pruebas (E4)", None, NVA_C),
            kpi("Distancia recorrida", f1(tr["distancia_m"]), "m", f"{f1(tr['dist_por_carro_m'], 2)} m por carro · "
                f"{R['dist_cm']:.0f} cm por viaje", None, AMBAR_MARCA),
            kpi("Tiempo en transporte", f1(tr["tiempo_s"]), "s", f"{f1(tr['tiempo_medio_s'], 2)} s por viaje", None, MARINO),
            kpi("Movimientos innecesarios", mv["frecuencia"], "eventos", f"{f1(mv['tiempo_s'])} s en esas operaciones",
                None, VINO),
        )
        a, b = st.columns(2)
        with a:
            if len(tr["por_tipo"]):
                tabla(tr["por_tipo"].rename(columns={"count": "Frecuencia", "sum": "Tiempo total (s)", "mean": "Tiempo medio (s)"})
                      .assign(**{"Distancia (m)": lambda x: x["Frecuencia"] * R["dist_cm"] / 100}).round(2),
                      "Desperdicios y eficiencia", "Transportes")
        with b:
            tabla(mv["detalle"].round(2), "Desperdicios y eficiencia", "Movimientos innecesarios", alto=260)

        seccion("Actividades que agregan y no agregan valor")
        vn = R["va_nva"]
        va_s = vn.loc[vn["Clasificación"] == "VA", "Tiempo (s)"].sum()
        nva_s = vn.loc[vn["Clasificación"] == "NVA", "Tiempo (s)"].sum()
        kgrid(
            kpi("Tiempo VA", f1(va_s / 60), "min", f"{f1(100 * va_s / (va_s + nva_s))} % del tiempo registrado", None, VA_C),
            kpi("Tiempo NVA", f1(nva_s / 60), "min", f"{f1(100 * nva_s / (va_s + nva_s))} % del tiempo registrado", None, NVA_C),
            kpi("NVA sin la ociosidad de E4", f1(100 * (nva_s - vn.iloc[2]["Tiempo (s)"]) / (va_s + nva_s - vn.iloc[2]["Tiempo (s)"])),
                "%", "Esperas, transporte, inspección y empaque", None, AMBAR_MARCA),
        )

        def va_actividad():
            v = vn.sort_values("Tiempo (s)")
            fig = go.Figure(go.Bar(x=v["Tiempo (s)"] / 60, y=v["Actividad"], orientation="h",
                                   marker_color=[VA_C if c == "VA" else NVA_C for c in v["Clasificación"]],
                                   text=[f"{c} · {p:.1f} %" for c, p in zip(v["Clasificación"], v["%"])],
                                   textposition="outside", cliponaxis=False,
                                   hovertemplate="%{y}<br>%{x:.1f} min<extra></extra>"))
            estilo(fig, "Tiempo por actividad", 400, sub="Azul = agrega valor (VA) · naranja = no agrega valor (NVA)")
            fig.update_xaxes(title="Minutos", range=[0, v["Tiempo (s)"].max() / 60 * 1.35])
            mostrar(fig, "Desperdicios y eficiencia", "VA vs NVA por actividad")

        def va_estacion():
            e = R["va_estacion"]
            x = [NOM_EST[s].split(" · ")[0] for s in e["Estación"]]
            fig = go.Figure([
                go.Bar(x=x, y=e["VA (s)"] / 60, name="Agrega valor (VA)", marker_color=VA_C, marker_line=dict(color="white", width=2)),
                go.Bar(x=x, y=e["NVA (s)"] / 60, name="No agrega valor (NVA)", marker_color=NVA_C,
                       marker_line=dict(color="white", width=2)),
            ])
            fig.update_layout(barmode="stack")
            estilo(fig, "VA y NVA por estación", 400)
            fig.update_yaxes(title="Minutos")
            mostrar(fig, "Desperdicios y eficiencia", "VA y NVA por estación")

        a, b = st.columns([1.3, 1])
        with a:
            seguro(va_actividad)
        with b:
            seguro(va_estacion)
        tabla(vn.round(2), "Desperdicios y eficiencia", "Clasificación VA / NVA")

        seccion("Desperdicios observados por tipo (según «Tipo de ciclo»)")

        def desperdicios_graf():
            dsp = R["desperdicios"]
            orden = dsp.groupby("Desperdicio")["Tiempo (s)"].sum().sort_values(ascending=False).index.tolist()
            fig = go.Figure()
            for e in ["E1", "E2", "E3"]:
                q = dsp[dsp["Estación"] == e].set_index("Desperdicio").reindex(orden)
                fig.add_trace(go.Bar(x=orden, y=q["Tiempo (s)"].fillna(0) / 60, name=NOM_EST[e], marker_color=C_EST[e],
                                     marker_line=dict(color="white", width=2), customdata=q["Frecuencia"].fillna(0),
                                     hovertemplate="%{x}<br>%{y:.1f} min · %{customdata} eventos<extra>" + e + "</extra>"))
            fig.update_layout(barmode="stack")
            estilo(fig, "Desperdicios por tipo y estación", 420, sub="Tiempo de los ciclos marcados con algún desperdicio en «Tipo de ciclo»")
            fig.update_yaxes(title="Minutos")
            mostrar(fig, "Desperdicios y eficiencia", "Desperdicios por tipo")

        seguro(desperdicios_graf)
        tabla(R["desperdicios"].round(2), "Desperdicios y eficiencia", "Desperdicios por tipo")

    # =============================================================================
    # 5 · DATOS Y CALIDAD DE DATOS
    # =============================================================================
    if SEC == OPC[5]:
        bit = D["bitacora"]
        ct4 = R["ct4"]
        notas = pr.revisar(D, R)
        seccion("Calidad de los datos")
        for n in notas or ["Sin observaciones."]:
            st.markdown(f'<div class="hall">{n}</div>', unsafe_allow_html=True)
        if len(bit):
            with st.expander("Ver celdas corregidas"):
                tabla(bit, "Datos", "Celdas corregidas")

        seccion("Explorador de datos")
        opciones = {
            "Operaciones E1–E3 (limpias)": D["ops"], "Estación 4 (por operación)": D["e4"],
            "Estación 4 (por carro)": ct4, "E4 Pruebas": D["pruebas"], "Tiempos de ciclo": R["ciclos"],
            "Lead time por carro": R["lead_time"], "Esperas": R["esperas"], "Paros": R["paros"],
            "Defectos": R["defectos"], "Métricas Lean (Sheet)": D["metricas"],
        }
        elegido = st.selectbox("Tabla", list(opciones))
        dfv = opciones[elegido]
        tabla(dfv, alto=420)
        st.download_button("Descargar esta tabla (CSV)", dfv.to_csv(index=False).encode("utf-8-sig"),
                           file_name=f"{re.sub(r'[^A-Za-z0-9]+', '_', elegido)}.csv", mime="text/csv")

    # =============================================================================
    # 6 · EXPORTAR
    # =============================================================================
    def reporte_html() -> str:
        partes, js, sec_act = [], "inline", None
        for sec, tit, fig in FIGURAS:
            if sec != sec_act:
                partes.append(f"<h2>{html.escape(sec)}</h2>")
                sec_act = sec
            partes.append(f"<div class='fig'>{fig.to_html(full_html=False, include_plotlyjs=js, config={'displaylogo': False})}</div>")
            js = False
        tablas = "".join(f"<h3>{html.escape(s)} · {html.escape(t)}</h3>"
                         f"{d.to_html(index=False, classes='t', na_rep='', float_format=lambda x: f'{x:,.2f}')}"
                         for s, t, d in TABLAS)
        hall = "".join(f"<div class='hall'>{i} {t}</div>" for i, t in HALL)
        logo = f'<img src="data:image/png;base64,{LOGO}" style="height:60px;background:#fff;border-radius:12px;padding:8px">' if LOGO else ""
        return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{TITULO} · {EMPRESA}</title><style>
    body{{font-family:'Open Sans',Segoe UI,Arial,sans-serif;margin:0;background:#f4f6fa;color:{TINTA}}}.w{{max-width:1250px;margin:auto;padding:24px}}
    .hero{{background:linear-gradient(115deg,{MARINO},#1b64be);color:#fff;border-radius:20px;padding:24px 28px;display:flex;gap:20px;align-items:center;border-bottom:8px solid {AMBAR_MARCA}}}
    .hero h1{{margin:4px 0;font-family:Montserrat,Segoe UI,sans-serif}} h2{{color:{MARINO};border-bottom:3px solid {AMBAR_MARCA};display:inline-block;margin-top:34px;font-family:Montserrat,Segoe UI}}
    h3{{color:{TINTA2};font-size:.95rem}} .fig{{background:#fff;border:1px solid #e3e7ef;border-radius:14px;padding:10px 14px;margin:12px 0}}
    .hall{{background:#fff;border-left:5px solid {NARANJA_MARCA};padding:9px 13px;margin:7px 0;border-radius:0 12px 12px 0}}
    table.t{{border-collapse:collapse;width:100%;background:#fff;font-size:.82rem;margin-bottom:10px}}table.t th{{background:{MARINO};color:#fff;padding:6px;text-align:left}}
    table.t td{{padding:5px 6px;border-bottom:1px solid #eef1f5}} footer{{text-align:center;color:{TINTA2};font-size:.8rem;margin:28px}}
    </style></head><body><div class="w"><div class="hero">{logo}<div><div style="opacity:.85;font-size:.8rem;letter-spacing:.12em;text-transform:uppercase">{EMPRESA}</div>
    <h1>{TITULO}</h1><div>{SUBTITULO} · {periodo}</div><div style="opacity:.8;font-size:.85rem;margin-top:6px">Datos leídos: {HORA} · Takt {TAKT:.0f} s</div></div></div>
    <h2>Hallazgos clave</h2>{hall}{''.join(partes)}<h2>Tablas</h2>{tablas}
    <footer>{EMPRESA} · Generado desde el Dashboard Lean el {datetime.now(ZONA):%d/%m/%Y %H:%M}</footer></div></body></html>"""


    if SEC == OPC[6]:
        seccion("Reporte HTML de respaldo")
        st.markdown("Genera **un solo archivo .html** con todas las gráficas interactivas, los hallazgos y las tablas, con los "
                    "datos de este momento. Funciona **sin internet**: es tu respaldo para la defensa o un anexo del informe.")
        if st.button("Preparar reporte", type="primary"):
            st.session_state["rep"] = reporte_html().encode("utf-8")
            st.session_state["rep_nom"] = f"Reporte_Lean_Analizar_{datetime.now(ZONA):%Y%m%d_%H%M}.html"
        if "rep" in st.session_state:
            st.download_button("Descargar reporte HTML", st.session_state["rep"], file_name=st.session_state["rep_nom"],
                               mime="text/html")
        st.caption(f"Incluye {len(FIGURAS)} gráficas y {len(TABLAS)} tablas.")

