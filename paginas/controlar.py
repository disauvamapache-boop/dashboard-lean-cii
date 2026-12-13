"""FASE 5 · CONTROLAR — plan de control, matriz de riesgos y auditoría interna ISO 9001:2015."""
from __future__ import annotations

from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from paginas import datos_fases as D
from paginas import spc
from ui import (AMBAR_MARCA, AQUA, BIEN, C_EST, GRIS, MAL, MARINO, NARANJA_MARCA, RAIZ, TINTA2, VINO, chips, e, estilo,
                ficha, galeria, kgrid, kpi, mini_hero, mostrar, seccion, secciones, seguro, tabla)

OPC = ["Plan de control", "Gráficas de control", "Matriz de riesgos", "Auditoría interna"]


def render():
    mini_hero("Fase 5 · Controlar", "Cómo sostenemos la mejora",
              "Plan de control, riesgos y auditoría interna (ISO 9001:2015 · ISO 19011:2018).")
    SEC = secciones("controlar", OPC)

    if SEC == OPC[0]:
        kgrid(kpi("Variables controladas", len(D.PLAN_CONTROL), "", "En 4 pasos del proceso", None, MARINO),
              kpi("Cartas X-R", 4, "", "Distancia de hilo y CTQ de rampa", None, AQUA),
              kpi("Cartas P / NP", 2, "", "Defectuosos y empaque", None, NARANJA_MARCA),
              kpi("Autorizado", "24/09/2026", "", "Elaboró L. Vargas · Revisó M. J. Hernández", None, AMBAR_MARCA))

        def flujo():
            pasos = list(dict.fromkeys(p[0] for p in D.PLAN_CONTROL))
            nodos = pasos + [p[1] for p in D.PLAN_CONTROL] + ["Reproceso", "Scrap"]
            idx = {n: i for i, n in enumerate(nodos)}
            src, tgt, val, col = [], [], [], []
            for paso, var, *_r, reac in D.PLAN_CONTROL:
                src += [idx[paso], idx[var]]; tgt += [idx[var], idx[reac]]; val += [1, 1]
                col += ["rgba(11,61,140,.25)", "rgba(220,60,61,.25)" if reac == "Scrap" else "rgba(248,128,42,.3)"]
            colores = [MARINO] * len(pasos) + [AQUA] * len(D.PLAN_CONTROL) + [NARANJA_MARCA, MAL]
            fig = go.Figure(go.Sankey(node=dict(label=nodos, color=colores, pad=18, thickness=18),
                                      link=dict(source=src, target=tgt, value=val, color=col)))
            mostrar(estilo(fig, "Paso → variable → reacción si no cumple", 430), "Controlar", "Flujo plan de control")
        seguro(flujo)
        df = pd.DataFrame(D.PLAN_CONTROL, columns=["Paso", "Variable", "Unidad", "Gráfico", "Frecuencia", "Reacción"])
        tabla(df, "Controlar", "Plan de control")
        st.markdown(chips(["Hilo: ajustar tensión (WI-005-E5)", "Distancia: alinear ejes (WI-006-E6)",
                           "Tiempo: verificar fricción y lubricar", "Empaque: checklist"], "🔎"), unsafe_allow_html=True)

    elif SEC == OPC[1]:
        graficas_control()

    elif SEC == OPC[2]:
        def pesas():
            d = sorted(D.RIESGOS, key=lambda r: r[1])
            fig = go.Figure()
            for et, a, b in d:
                fig.add_scatter(x=[b, a], y=[et, et], mode="lines", line=dict(color="#d0d4dc", width=7), showlegend=False,
                                hoverinfo="skip")
            fig.add_scatter(x=[r[1] for r in d], y=[r[0] for r in d], mode="markers+text", name="NPR inicial",
                            text=[r[1] for r in d], textposition="top center",
                            marker=dict(size=18, color=MAL, line=dict(color="white", width=2)))
            fig.add_scatter(x=[r[2] for r in d], y=[r[0] for r in d], mode="markers", name="NPR con acciones",
                            hovertemplate="%{y}: NPR %{x}<extra></extra>",
                            marker=dict(size=18, color=BIEN, line=dict(color="white", width=2)))
            fig.update_xaxes(title="NPR")
            mostrar(estilo(fig, "Riesgos críticos de 900 a 54", 460, "Rodete, poka-yoke de posicionamiento y longitud optimizada"),
                    "Controlar", "Riesgos")
        seguro(pesas)
        kgrid(kpi("NPR total inicial", sum(r[1] for r in D.RIESGOS), "", "5 riesgos", None, MAL),
              kpi("NPR total con acciones", sum(r[2] for r in D.RIESGOS), "", "Responsables por operador",
                  ("ok", f"−{100 * (1 - sum(r[2] for r in D.RIESGOS) / sum(r[1] for r in D.RIESGOS)):.0f} %"), BIEN),
              kpi("Implementación", "30/11/2026", "", "Antes de la semana con mejoras", None, MARINO))

    else:
        a = D.AUDITORIA
        kgrid(kpi("Requisitos adecuados", a["ad"], "AD", "", ("ok", "Conforme"), BIEN),
              kpi("No conformidades", a["nc"], "NC", "Menores, con acción correctiva", ("alerta", "Atender"), MAL),
              kpi("No aplica", a["na"], "NA", "8.3 y 8.5.3 justificados", None, GRIS),
              kpi("Madurez del SGC", f'<span style="font-size:1.25rem">{a["nivel"]}</span>', "", "En consolidación", None, AMBAR_MARCA),
              kpi("Fecha", '<span style="font-size:1.25rem">3 dic 2026</span>', "", f"Líder: {a['lider']}", None, MARINO))
        c1, c2 = st.columns([1, 1.4])

        def dona():
            fig = go.Figure(go.Pie(labels=["Adecuado", "No conforme", "No aplica"], values=[a["ad"], a["nc"], a["na"]],
                                   hole=.62, sort=False, marker=dict(colors=[BIEN, MAL, GRIS], line=dict(color="white", width=2)),
                                   textinfo="value"))
            fig.add_annotation(text=f"<b>{100 * a['ad'] / (a['ad'] + a['nc']):.0f} %</b><br>conforme", showarrow=False,
                               font=dict(size=20, color=MARINO))
            mostrar(estilo(fig, "Resultado por requisito", 380, a["norma"]), "Controlar", "Auditoría")

        def gantt():
            hoy = "2026-12-03 "
            fig = go.Figure()
            for i, (act, h0, h1) in enumerate(D.AGENDA_AUDIT):
                t0 = datetime.fromisoformat(hoy + h0); t1 = datetime.fromisoformat(hoy + h1)
                fig.add_bar(base=[t0], x=[(t1 - t0).total_seconds() * 1000], y=[act], orientation="h",
                            marker_color=[MARINO, AQUA, NARANJA_MARCA, NARANJA_MARCA, NARANJA_MARCA, AMBAR_MARCA, VINO, MARINO][i],
                            showlegend=False, hovertemplate=f"{act}: {h0}–{h1}<extra></extra>")
            fig.update_xaxes(type="date", tickformat="%H:%M")
            fig.update_yaxes(autorange="reversed")
            mostrar(estilo(fig, "Plan de auditoría · 3 de diciembre", 380, "3 procesos auditados en paralelo"),
                    "Controlar", "Agenda")
        with c1:
            seguro(dona)
        with c2:
            seguro(gantt)
        seccion("No conformidades")
        cc = st.columns(3)
        for c, (req, tit, txt) in zip(cc, D.NO_CONF):
            with c:
                st.markdown(ficha(f"{req} · {tit}", e(txt), MAL, "⚠️"), unsafe_allow_html=True)
        st.markdown(chips(["Señalización visual y kanban", "Tablero de indicadores de calidad", "Checklist de etiquetado NOM-015"],
                          "💡"), unsafe_allow_html=True)
        with st.expander("🔎 Ver informe de auditoría (hoja de no conformidades)"):
            galeria([("k_auditoria_nc.png", "Informe de auditoría interna · ITM")], cols=1)


def graficas_control():
    sem = secciones("ctrl_sem", ["Semana 2 · antes de la mejora", "Semana 3 · con mejoras (en vivo)"])
    ver_spec = st.toggle("Mostrar límites de especificación (240–720 s)", value=False, key="ctrl_spec")
    if sem.startswith("Semana 2"):
        et, val = spc.serie_am()
        color, origen = "#8a93a3", "Estación 5 (cuello de botella) · 14 carros completos · 2.1 Base de Datos Semana AM"
    else:
        et, val, hora, err = spc.serie_dm()
        if err or not val:
            st.warning(f"No pude leer el Google Sheet ahora: {err}")
            return
        color, origen = MARINO, f"Estación 3 (cuello de botella) · {len(val)} carros · Google Sheet, actualizado {hora}"

    def graf():
        fig, r = spc.figura(et, val, color, (240, 720) if ver_spec else None)
        estilo(fig, f"Carta I-MR del tiempo de ciclo · {sem.split(' ·')[0]}", 600, origen)
        fig.update_layout(showlegend=False, margin=dict(r=130))
        mostrar(fig, "Controlar", f"I-MR {sem}")
        return r
    r = seguro(graf) or spc.imr(val)
    n_f, n_r = int(r["fuera"].sum()), int(r["racha"].any())
    kgrid(kpi("Media (X̄)", f"{r['media']:.2f}", "s", f"n = {len(val)} carros", None, MARINO),
          kpi("σ corto plazo", f"{r['s']:.2f}", "s", f"MR̄ / 1.128 = {r['mrb']:.2f} / 1.128", None, AQUA),
          kpi("Límites de control", f"{r['lci']:.0f} – {r['lcs']:.0f}", "s", f"Ancho {r['lcs'] - r['lci']:.0f} s", None,
              NARANJA_MARCA),
          kpi("Puntos fuera de control", n_f, "", f"Carta I, prueba 1 (±3σ) · carta MR: {int(r['fuera_mr'].sum())}", ("ok", "Estable") if n_f == 0 else ("alerta", "Revisar"),
              BIEN if n_f == 0 else MAL),
          kpi("Rachas (9 del mismo lado)", n_r, "", "Prueba 2", ("ok", "Sin rachas") if n_r == 0 else ("alerta", "Tendencia"),
              BIEN if n_r == 0 else MAL))
