"""Página de la fase DEFINIR (contenido extraído de los anexos del Capítulo 1)."""
from __future__ import annotations

import html
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go

RAIZ = Path(__file__).resolve().parent.parent  # carpeta del proyecto


def cargar() -> dict:
    return json.loads((RAIZ / "fases" / "definir.json").read_text(encoding="utf-8"))


def _e(t) -> str:
    return html.escape(str(t)).replace("\n", "<br>")


GRIS_T = "#8a8f99"


def ficha(titulo: str, cuerpo: str, color: str, icono: str = "") -> str:
    return (f'<div class="ficha" style="--c:{color}"><div class="ft">{icono} {_e(titulo)}</div>'
            f'<div class="fb">{cuerpo}</div></div>')


def lista(items) -> str:
    return "<ul>" + "".join(f"<li>{_e(i)}</li>" for i in items if str(i).strip()) + "</ul>"


OPC = ["Project Charter", "Formato A3", "QFD → CTQ", "SIPOC", "VSM", "Operaciones y flujo", "MRP"]

A3 = {
    "lider": "Lizeth Vargas Canales", "fecha": "6/dic/2026",
    "problema": ("Se cuenta con una línea de producción ineficiente que no nos permite cumplir con las especificaciones "
                 "del cliente: que el carrito recorra una distancia en línea recta de 200 cm ± 5 cm, que no presente "
                 "desviación lateral mayor a ± 5 cm, que presente un tiempo de recorrido estandarizado, una producción de "
                 "5 piezas/hora con un scrap ≤ 5 %, variabilidad mínima, sin desprendimientos del producto, capacidad del "
                 "proceso Cp y Cpk ≥ 1.33 y un empaque resistente y funcional."),
    "situacion": ("Al realizar el Takt Time y generar una gráfica con los tiempos en cada estación se detecta como cuello "
                  "de botella la estación 5, encargada del armado de P8, E4 y Ensamble Final."),
    "objetivos": ["Lograr que recorra una distancia de 200 cm con tolerancia de ± 5 cm.",
                  "Que no presente desviación lateral mayor a ± 5 cm respecto a la línea central.",
                  "Tener un tiempo de recorrido estandarizado."],
    "contramedidas": [
        ("Estandarizar el proceso", "Desarrollar y aplicar estándares de trabajo para reducir la variabilidad y mejorar la eficiencia."),
        ("Capacitar al personal", "Capacitar a los empleados para dominar el ensamblado, reduciendo errores y aumentando la productividad."),
        ("Rediseño de procesos", "Balancear la línea para que las estaciones tengan un tiempo de ensamble similar; implementar Kanban, "
                                 "poka-yokes y herramientas Lean para cumplir con los requerimientos.")],
    "seguimiento": ["Hacer un registro de los tiempos de ciclo de cada estación y actividad que integre el proceso.",
                    "Inspecciones periódicas para asegurar el cumplimiento del estándar en cada estación a través de listas de verificación.",
                    "Evaluar la efectividad de los cambios realizados en el personal y en las estaciones de ensamble."],
    "tc_t1": [304, 323, 151, 270, 906, 279], "tc_actual": [245, 262, 248, 268, 710, 637],
}


def render():
    import streamlit as st
    from ui import (AMBAR_MARCA as AMBAR, AQUA, BIEN, MAL, MARINO, NARANJA_MARCA as NARANJA, TINTA2, VINO, estilo,
                    chips, imagen, kgrid, kpi, mostrar, secciones, seccion, seguro, tabla)
    D = cargar()

    st.markdown(f"""<style>
    .ficha {{background:white;border:1px solid #e3e7ef;border-top:4px solid var(--c);border-radius:14px;
            padding:14px 16px;margin-bottom:12px;box-shadow:0 2px 10px rgba(11,61,140,.05);}}
    .ficha .ft {{font-family:Montserrat;font-weight:800;color:{MARINO};font-size:.95rem;margin-bottom:6px;}}
    .ficha .fb {{font-size:.9rem;line-height:1.45;}}
    .ficha ul {{margin:0;padding-left:18px;}} .ficha li {{margin:3px 0;}}
    .chipz {{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 12px 0;}}
    .chipz span {{background:#eef2f8;color:{MARINO};border:1px solid #d9e2f1;border-radius:999px;padding:5px 12px;
                 font-size:.84rem;font-weight:600;}}
    .tl {{display:flex;gap:0;margin:8px 0 16px 0;}}
    .tl .st {{flex:1;text-align:center;position:relative;padding-top:34px;font-size:.82rem;}}
    .tl .st:before {{content:"";position:absolute;top:14px;left:0;right:0;height:4px;background:#dfe5ef;}}
    .tl .st .dot {{position:absolute;top:4px;left:50%;transform:translateX(-50%);width:24px;height:24px;border-radius:50%;
                  background:#dfe5ef;border:3px solid white;box-shadow:0 0 0 2px #dfe5ef;}}
    .tl .st.hok .dot {{background:{BIEN};box-shadow:0 0 0 2px {BIEN};}} .tl .st.hok:before {{background:{BIEN};}}
    .tl .st.hnow .dot {{background:{AMBAR};box-shadow:0 0 0 2px {AMBAR};}}
    .tl .st b {{display:block;font-family:Montserrat;color:{MARINO};}}
    .flujo {{display:flex;gap:8px;align-items:stretch;overflow-x:auto;margin:6px 0 14px 0;}}
    .flujo .pz {{flex:1;min-width:110px;background:{MARINO};color:white;border-radius:12px;padding:10px;text-align:center;
                font-family:Montserrat;font-weight:700;font-size:.85rem;}}
    .flujo .pz small {{display:block;font-family:'Open Sans';font-weight:400;opacity:.85;font-size:.72rem;margin-top:3px;}}
    .flujo .ar {{align-self:center;color:{NARANJA};font-size:1.3rem;font-weight:800;}}
    .sipoc h5 {{font-family:Montserrat;color:white;background:var(--c);border-radius:10px 10px 0 0;margin:0;padding:8px 12px;}}
    .sipoc .cuerpo {{background:white;border:1px solid #e3e7ef;border-top:0;border-radius:0 0 10px 10px;padding:10px 12px;
                    font-size:.85rem;min-height:150px;}}
    </style>""", unsafe_allow_html=True)

    SEC = secciones("definir", OPC)
    C = D["charter"]
    comp = {s["titulo"]: s for s in C["complemento"]}

    # ------------------------------------------------------------------ CHARTER
    if SEC == OPC[0]:
        gen = dict(comp.get("Datos generales", {}).get("filas", []))
        kgrid(*[kpi(k, f'<span style="font-size:1.05rem">{_e(v)}</span>', "", "", None, c)
                for (k, v), c in zip(gen.items(), [MARINO, NARANJA, AQUA, AMBAR, VINO])])

        seccion("El problema en cifras")
        kgrid(kpi("Scrap", "94.44", "%", "17 de 18 carros (E6)", ("alerta", "Meta ≤ 5 %"), MAL),
              kpi("Capacidad", "−0.13", "Ppk", "Pp 0.19 · clase 4", ("alerta", "Meta ≥ 1.33"), VINO),
              kpi("Defectos", "708,998", "PPM", "Ciclos fuera de especificación", ("alerta", "Meta 3.4 PPM"), NARANJA),
              kpi("Cuello de botella", "E5", "", "691.86 s vs takt 540 s", ("alerta", "128 % del takt"), AMBAR),
              kpi("Costo unitario", "$1,726.66", "MXN", "$43,166.40 MXN por semana", None, MARINO))

        a, b = st.columns([1, 1])
        with a:
            seccion("Objetivo")
            st.markdown('<div class="hall" style="border-left-color:#0aac23">Reducir la variabilidad, mejorar el flujo y '
                        'cumplir los CTQ del cliente con Lean Six Sigma (DMAIC).</div>', unsafe_allow_html=True)
            st.markdown(chips(C["metas"]), unsafe_allow_html=True)
        with b:
            seccion("Variables del proyecto")
            st.markdown("**Respuestas (Y)**")
            st.markdown(chips([y.split("(")[0].strip() for y in C["ys"]]), unsafe_allow_html=True)
            st.markdown("**Factores (X)**")
            st.markdown(chips([x.split("(")[0].strip() for x in C["xs"]]), unsafe_allow_html=True)

        seccion("CTQ's del cliente")
        f = comp.get("CTQ's del cliente", {}).get("filas", [])
        if f:
            paleta = [MARINO, NARANJA, AQUA, AMBAR, VINO, BIEN, MAL, MARINO, NARANJA]
            kgrid(*[kpi(n, f'<span style="font-size:1.05rem">{_e(v)}</span>', "", "", None, paleta[i % len(paleta)])
                    for i, (n, v) in enumerate(f[1:])])

        seccion("Hitos DMAIC")
        estados = []
        for hh in C["hitos"]:
            fase = hh[0].rstrip(":")
            est = " · ".join(hh[1:])
            clase = "hok" if "Completado" in est else "hnow" if "Siguiente" in est else ""
            estados.append(f'<div class="st {clase}"><div class="dot"></div><b>{_e(fase)}</b>{_e(est)}</div>')
        st.markdown('<div class="tl">' + "".join(estados) + "</div>", unsafe_allow_html=True)

        with st.expander("🔎 Problema, objetivo y caso de negocio (texto completo)"):
            st.markdown(ficha("Declaración del problema", f"<p>{_e(C['problema'])}</p>" + lista(C["evidencia"]), MAL, ""),
                        unsafe_allow_html=True)
            st.markdown(ficha("Objetivo", _e(comp.get("Objetivo", {}).get("texto", "")), BIEN, ""), unsafe_allow_html=True)
            st.markdown(ficha("Caso de negocio", _e(comp.get("Caso de negocio", {}).get("texto", "")), AMBAR, ""),
                        unsafe_allow_html=True)
            st.markdown(ficha("Variables (texto completo)", lista(C["ys"] + C["xs"]), AQUA, ""), unsafe_allow_html=True)
        with st.expander("🔎 Alcance, beneficios y costos"):
            dentro, _, fuera = C["dentro_fuera"].partition("\n")
            st.markdown(ficha("Inicio → Fin", _e(C["alcance"]), MARINO, ""), unsafe_allow_html=True)
            st.markdown(ficha("Dentro / fuera del alcance", f"<p><b>Dentro:</b> {_e(dentro.replace('Dentro:', '').strip())}</p>"
                              f"<p><b>Fuera:</b> {_e(fuera.replace('Fuera:', '').strip())}</p>", AQUA, ""), unsafe_allow_html=True)
            st.markdown(ficha("Beneficio y costo", _e(C["beneficios"]), AMBAR, ""), unsafe_allow_html=True)
        with st.expander("🔎 Línea base, riesgos, equipo y aprobación"):
            for t in ("Línea base", "Riesgos principales", "Equipo y roles"):
                f = comp.get(t, {}).get("filas", [])
                if f:
                    st.markdown(f"**{t}**")
                    tabla(pd.DataFrame(f[1:], columns=f[0]))
            st.markdown(chips(C["integrantes"]), unsafe_allow_html=True)
            apr = comp.get("Aprobación", {}).get("filas", [])
            if apr:
                firmas = [x.replace("_", "").replace("\n\n", "\n").strip() for x in apr[0] if x]
                st.markdown(chips([f"{fz.splitlines()[0]} — {fz.splitlines()[-1]}" for fz in firmas]), unsafe_allow_html=True)

    # ------------------------------------------------------------------ A3
    if SEC == OPC[1]:
        kgrid(kpi("Líder del A3", f'<span style="font-size:1.05rem">{_e(A3["lider"])}</span>', "", "", None, MARINO),
              kpi("Fecha", f'<span style="font-size:1.05rem">{_e(A3["fecha"])}</span>', "", "", None, AMBAR),
              kpi("Cuello de botella", "E5", "", "710 s vs takt 540 s (semana 2)", ("alerta", "131 % del takt"), MAL))
        st.markdown('<div class="hall" style="border-left-color:#dc3c3d"><b>Problema:</b> la línea no cumple las '
                    'especificaciones del cliente (distancia, desviación, tiempo, productividad, scrap y capacidad).</div>',
                    unsafe_allow_html=True)
        st.markdown("**Objetivos**")
        st.markdown(chips(["Distancia 200 ± 5 cm", "Desviación lateral ≤ 5 cm", "Tiempo de recorrido estandarizado"]),
                    unsafe_allow_html=True)
        cols = st.columns(3)
        for col, (t, x), c in zip(cols, A3["contramedidas"], [MARINO, NARANJA, AQUA]):
            col.markdown(ficha(t, _e(x.split(";")[0].split(".")[0] + "."), c, ""), unsafe_allow_html=True)
        with st.expander("🔎 Texto completo del A3"):
            st.markdown(ficha("Antecedentes y problema", _e(A3["problema"]), MAL, ""), unsafe_allow_html=True)
            st.markdown(ficha("Situación actual", _e(A3["situacion"]), AMBAR, ""), unsafe_allow_html=True)
            st.markdown(ficha("Contramedidas", "".join(f"<p><b>{_e(t)}:</b> {_e(x)}</p>" for t, x in A3["contramedidas"]),
                              AQUA, ""), unsafe_allow_html=True)

        def tc_t1_actual():
            x = [f"E{i}" for i in range(1, 7)]
            fig = go.Figure([
                go.Bar(x=x, y=A3["tc_t1"], name="T-1 · semana 1 (takt 720 s)", marker_color="#9dc8f7",
                       text=A3["tc_t1"], textposition="outside", cliponaxis=False),
                go.Bar(x=x, y=A3["tc_actual"], name="Actual · semana 2 (takt 540 s)", marker_color=MARINO,
                       text=A3["tc_actual"], textposition="outside", cliponaxis=False)])
            fig.add_hline(y=720, line=dict(color=GRIS_T, dash="dot", width=1.5), annotation_text="Takt 720 s",
                          annotation_position="top left")
            fig.add_hline(y=540, line=dict(color=MAL, dash="dash", width=2), annotation_text="<b>Takt 540 s</b>",
                          annotation_position="top right", annotation_font=dict(color=MAL),
                          annotation_bgcolor="rgba(255,255,255,.85)")
            estilo(fig, "Tiempo de ciclo por estación: T-1 vs actual", 420, sub="Semana 1 (VSM) vs semana 2 (230 ciclos)")
            fig.update_yaxes(title="Segundos", range=[0, 1000])
            mostrar(fig, "Definir", "A3 · T-1 vs actual")
        seguro(tc_t1_actual)
        seccion("Análisis de causa raíz (Ishikawa)")
        imagen(RAIZ / "assets" / "a3_ishikawa.png")
        a, b = st.columns([1, 1.1])
        with a:
            seccion("Seguimiento")
            st.markdown(chips(["Registro de tiempos de ciclo", "Listas de verificación por estación",
                               "Evaluar efectividad de los cambios"]), unsafe_allow_html=True)
        with b:
            seccion("Cronograma DMAIC (semanas)")
            imagen(RAIZ / "assets" / "a3_cronograma.png")

    # ------------------------------------------------------------------ QFD
    if SEC == OPC[2]:
        nivel = st.radio("Nivel del QFD", ["1.er nivel: QUÉ's del cliente → CÓMO's",
                                           "2.º nivel: CÓMO's → especificaciones técnicas"], horizontal=True)
        Q = D["qfd1"] if nivel.startswith("1") else D["qfd2"]
        ind = Q["indicadores"]
        rel = ind.get("Puntuación relativa") or []
        prio = ind.get("Priorización de los cómo´s") or []
        comos = Q["comos"]

        def corto(t, n=42):
            t = " ".join(t.split())
            return t if len(t) <= n else t[:n - 1] + "…"

        def matriz():
            z = np.array([q["rel"] for q in Q["ques"]], dtype=float)
            y = [f"{corto(q['que'])} (P{int(q['prioridad'] or 0)})" for q in Q["ques"]]
            x = [corto(c, 26) for c in comos]
            custom = [[f"{q['que']}<br><b>{c}</b>" for c in comos] for q in Q["ques"]]
            fig = go.Figure(go.Heatmap(
                z=z, x=x, y=y, text=z.astype(int), texttemplate="%{text}", customdata=custom,
                colorscale=[[0, "#eef4fd"], [0.12, "#cce3fd"], [0.4, "#6aabf1"], [1, "#0e3d7e"]], zmin=0, zmax=9,
                xgap=3, ygap=3, showscale=False,
                hovertemplate="%{customdata}<br>Relación: %{z}<extra></extra>"))
            estilo(fig, "Matriz de relaciones", 90 + 38 * len(y), sub="9 = fuerte · 3 = media · 1 = débil · (P) = prioridad del cliente")
            fig.update_yaxes(autorange="reversed", showgrid=False)
            fig.update_xaxes(side="top", tickangle=-35, showgrid=False)
            fig.update_layout(margin=dict(t=230))
            mostrar(fig, "Definir", f"QFD {nivel[:7]} · matriz")

        def ranking():
            if not rel:
                return
            df = pd.DataFrame({"Cómo": comos, "Relativa": [100 * (r or 0) for r in rel],
                               "Rank": [int(p or 0) for p in prio] if prio else range(1, len(comos) + 1),
                               "Dificultad": ind.get("Coeficiente de Dificultad") or [None] * len(comos)})
            df = df.sort_values("Relativa")
            fig = go.Figure(go.Bar(
                x=df["Relativa"], y=[corto(c, 40) for c in df["Cómo"]], orientation="h",
                marker_color=[NARANJA if r <= 3 else MARINO for r in df["Rank"]],
                text=[f"#{r} · {v:.1f} %" for r, v in zip(df["Rank"], df["Relativa"])], textposition="outside",
                cliponaxis=False, customdata=df["Dificultad"],
                hovertemplate="%{y}<br>%{x:.2f} % · dificultad %{customdata}<extra></extra>"))
            estilo(fig, "Priorización de los CÓMO's", 90 + 34 * len(df), sub="Puntuación relativa · naranja = top 3")
            fig.update_xaxes(title="Puntuación relativa (%)", range=[0, df["Relativa"].max() * 1.35])
            mostrar(fig, "Definir", f"QFD {nivel[:7]} · priorización")

        a, b = st.columns([1.5, 1])
        with a:
            seguro(matriz)
        with b:
            seguro(ranking)

        seccion("Comparación con competidores")
        filas = [[c["marca"]] + c["valores"] for c in Q["cuantificacion"]]
        if filas:
            tabla(pd.DataFrame(filas, columns=["Marca"] + [corto(c, 30) for c in comos]))
        if nivel.startswith("1"):
            def competidores():
                fig = go.Figure()
                ques = [corto(q["que"], 50) for q in Q["ques"]]
                for i, (nom, col, sim) in enumerate(zip(Q["competidores"], [MARINO, NARANJA, AQUA],
                                                        ["circle", "diamond", "square"])):
                    fig.add_trace(go.Scatter(x=[float(q["competidores"][i] or 0) for q in Q["ques"]], y=ques,
                                             mode="markers+lines", name=nom.strip(),
                                             marker=dict(size=11, color=col, symbol=sim, line=dict(color="white", width=1.5)),
                                             line=dict(color=col, width=1.5)))
                estilo(fig, "Evaluación competitiva por QUÉ", 80 + 36 * len(ques), sub="Escala 1 (bajo) – 5 (alto)")
                fig.update_xaxes(range=[0.5, 5.5], dtick=1, title="Calificación")
                fig.update_yaxes(autorange="reversed")
                mostrar(fig, "Definir", "QFD · competidores")
            seguro(competidores)
            seccion("CTQ's derivados del QFD")
            st.markdown('<div class="chipz">' + "".join(f"<span>{_e(c)}</span>" for c in Q.get("ctqs", [])) + "</div>",
                        unsafe_allow_html=True)
        else:
            seccion("Especificaciones técnicas derivadas")
            tabla(pd.DataFrame(Q.get("specs", []), columns=["CÓMO / característica", "Especificación"]))

    # ------------------------------------------------------------------ SIPOC
    if SEC == OPC[3]:
        S = D["sipoc"]
        st.markdown('<div class="flujo">' + '<div class="ar">➜</div>'.join(
            f'<div class="pz">{_e(p["proceso"])}<small>{len(p["actividades"])} actividades · '
            f'{len([e for e in p["entradas"] if e["tipo"] in ("S", "C")])} entradas</small></div>' for p in S) + "</div>",
            unsafe_allow_html=True)
        nombres = [p["proceso"] for p in S]
        sel = st.selectbox("Proceso", nombres, index=1 if len(nombres) > 1 else 0)
        p = next(x for x in S if x["proceso"] == sel)
        provs = sorted({e["proveedor"] for e in p["entradas"] if e["proveedor"]})
        mat = [e for e in p["entradas"] if e["tipo"] in ("S", "C")]
        cols = st.columns(5)
        bloques = [("S · Proveedores", lista(provs) or "—", MARINO),
                   ("I · Entradas", lista([f"{e['entrada']} ×{int(e['cantidad'])}" if e["cantidad"] else e["entrada"]
                                          for e in mat][:12]) + (f"<i>+{len(mat) - 12} más…</i>" if len(mat) > 12 else ""),
                    NARANJA),
                   ("P · Proceso", f"<b>{_e(p['operador'])}</b> · {_e(p['metodo'])}" + lista(p["actividades"]), AQUA),
                   ("O · Salidas", lista(p["salidas"]) + f"<p><b>Requerimientos:</b> {_e(p['requerimientos'])}</p>", AMBAR),
                   ("C · Cliente", _e(p["cliente"].title()), VINO)]
        for col, (t, cuerpo, color) in zip(cols, bloques):
            col.markdown(f'<div class="sipoc" style="--c:{color}"><h5>{t}</h5><div class="cuerpo">{cuerpo}</div></div>',
                         unsafe_allow_html=True)
        st.markdown("")
        ent = pd.DataFrame(p["entradas"]).rename(columns={
            "proveedor": "Proveedor", "entrada": "Entrada", "tipo": "Tipo", "cantidad": "Cantidad",
            "req_general": "Requerimiento general", "req_tecnico": "Requerimiento técnico"})
        tabla(ent, "Definir", f"SIPOC · {sel}", alto=320)
        st.caption("Tipo de entrada: S = estándar · C = controlable · N = ruido (ambiente) · X = crítica")

        def piezas_proceso():
            df = pd.DataFrame([{"Proceso": x["proceso"],
                                "Piezas": sum(e["cantidad"] or 0 for e in x["entradas"] if e["tipo"] in ("S", "C")),
                                "Tipos": len({e["entrada"] for e in x["entradas"] if e["tipo"] in ("S", "C")})} for x in S])
            fig = go.Figure(go.Bar(x=df["Proceso"], y=df["Piezas"], marker_color=MARINO, customdata=df["Tipos"],
                                   text=[f"{int(v)} pz · {t} tipos" for v, t in zip(df["Piezas"], df["Tipos"])],
                                   textposition="outside", cliponaxis=False,
                                   hovertemplate="%{x}<br>%{y} piezas · %{customdata} tipos<extra></extra>"))
            estilo(fig, "Entradas por proceso", 360, sub="Piezas y tipos de componente que recibe cada proceso")
            fig.update_yaxes(title="Piezas", range=[0, df["Piezas"].max() * 1.25])
            mostrar(fig, "Definir", "SIPOC · entradas por proceso")
        seguro(piezas_proceso)

    # ------------------------------------------------------------------ VSM
    if SEC == OPC[4]:
        V = D["vsm"]
        est = pd.DataFrame(V["estaciones"])
        cb = est.loc[est["tc"].idxmax()]
        kgrid(kpi("Lead time", "9.73", "días", "VSM actualizado · el Charter registra 9.16 días", None, AMBAR),
              kpi("Tiempo de valor agregado", f"{V['tva_s']:,.2f}", "s", "TVA del VSM", None, MARINO),
              kpi("Takt time", f"{V['takt_s']}", "s", "Jornada 45 min · 2,700 s disponibles", None, AQUA),
              kpi("Cuello de botella", cb["estacion"], "", f"TC {cb['tc']:.2f} s · {100 * cb['tc'] / V['takt_s']:.0f} % del takt",
                  ("alerta", "TC > takt"), MAL),
              kpi("Entrega al cliente", "0.2", "buenos/día", "Demanda: 5 carritos/día", ("alerta", "Scrap E6 94.44 %"), VINO))
        a, b = st.columns([1.1, 1])

        def tc_vsm():
            fig = go.Figure(go.Bar(
                x=[e.replace("Estación ", "E") for e in est["estacion"]], y=est["tc"],
                marker_color=[MAL if v > V["takt_s"] else MARINO for v in est["tc"]],
                text=[f"<b>{v:.0f} s</b>" for v in est["tc"]], textposition="inside", insidetextanchor="start",
                textfont=dict(color="white"), hovertemplate="%{x}<br>TC %{y:.2f} s<extra></extra>"))
            fig.add_hline(y=V["takt_s"], line=dict(color=MAL, dash="dash", width=2), annotation_text=f"<b>Takt {V['takt_s']} s</b>",
                          annotation_position="top left", annotation_font=dict(color=MAL),
                          annotation_bgcolor="rgba(255,255,255,.85)")
            estilo(fig, "Tiempo de ciclo por estación (VSM)", 380, sub="Rojo = supera el takt")
            fig.update_yaxes(title="Segundos")
            mostrar(fig, "Definir", "VSM · TC por estación")

        def escalera():
            e = V["escalera"]
            fig = go.Figure(go.Bar(x=[x[1] for x in e], y=[x[0] for x in e], orientation="h", marker_color=AMBAR,
                                   text=[f"{x[1]:.1f} días" for x in e], textposition="outside", cliponaxis=False))
            estilo(fig, "¿Dónde se va el lead time?", 380, sub="Días de inventario/espera entre procesos")
            fig.update_xaxes(title="Días", range=[0, max(x[1] for x in e) * 1.35])
            fig.update_yaxes(autorange="reversed")
            mostrar(fig, "Definir", "VSM · escalera de tiempo")

        with a:
            seguro(tc_vsm)
        with b:
            seguro(escalera)
        tabla(est.rename(columns={"estacion": "Estación", "tc": "TC (s)", "tcp": "TCP (s)", "tf": "TF (%)",
                                  "scrap": "Scrap"}), "Definir", "VSM · métricas por estación")
        st.markdown(" · ".join(f"{_e(x)}" for x in V["alertas"]))
        seccion("Mapa de flujo de valor (Anexo E)")
        imagen(RAIZ / "assets" / "vsm.png")

    # ------------------------------------------------------------------ DIAGRAMAS
    if SEC == OPC[5]:
        st.markdown('<div class="chipz"><span>● Operación</span><span>■ Inspección</span><span>◆ Operación + inspección / '
                    'decisión</span><span>▼ Almacenamiento</span><span>➜ Flujo de material entre estaciones</span></div>',
                    unsafe_allow_html=True)
        seccion("Diagrama de operaciones del proceso")
        imagen(RAIZ / "assets" / "diagrama_operaciones.png")
        seccion("Diagrama de flujo del proceso")
        imagen(RAIZ / "assets" / "diagrama_flujo.png")
        st.caption("Tip: pasa el cursor sobre la imagen y usa el botón de pantalla completa (⤢) para verla con detalle.")

    # ------------------------------------------------------------------ MRP
    if SEC == OPC[6]:
        M = D["mrp"]
        dat = {d[0]: d for d in M["datos"] if d[1] is not None}
        g = lambda k: dat.get(k, [k, None, ""])  # noqa: E731
        kgrid(kpi("Demanda", f"{g('Demanda semanal')[1]:.0f}", "carritos/sem", f"{g('Producción diaria requerida')[1]:.0f} por día",
                  None, MARINO),
              kpi("Takt time", f"{g('Takt time')[1]:.0f}", "s", f"{g('Tiempo disponible para producción')[1]:.0f} s disponibles/día",
                  None, AQUA),
              kpi("Kitting", f"{g('Tiempo destinado a kitting')[1]:.0f}", "s/día", "Tiempo reservado de la jornada", None, AMBAR),
              kpi("Horizonte", f"{g('Horizonte de planificación')[1]:.0f}", "días", "6 semanas · 5 carritos/día", None, VINO),
              kpi("Compras de MP", f"${M['compras_total']:,.2f}", "MXN", f"{len(M['compras'])} artículos en 6 semanas", None, NARANJA))
        a, b = st.columns([1, 1.2])

        def bom():
            ids, labels, parents = [], [], []
            ruta = {}
            for niv, cod, desc, padre, _ in M["ldm"]:
                pid = ruta.get(padre, "") if padre not in ("-", "") else ""
                nid = f"{pid}/{cod}" if pid else cod
                ruta[cod] = nid
                ids.append(nid)
                labels.append(f"{cod}<br>{desc.split('(')[-1].rstrip(')')}" if "(" in desc else cod)
                parents.append(pid)
            fig = go.Figure(go.Sunburst(ids=ids, labels=labels, parents=parents,
                                        marker=dict(colors=[MARINO, NARANJA, AQUA, AMBAR, AQUA, AMBAR, VINO][:len(ids)],
                                                    line=dict(color="white", width=2)),
                                        insidetextorientation="radial", hovertemplate="%{id}<extra></extra>"))
            estilo(fig, "Lista de materiales (estructura del producto)", 420, sub="Del carrito terminado a las partes por estación")
            mostrar(fig, "Definir", "MRP · lista de materiales")

        def compras_semana():
            sem = np.zeros(6)
            for c in M["compras"]:
                sem += np.array(c["semanas"]) * (c["precio"] or 0)
            atraso = sum((c["atraso"] or 0) * (c["precio"] or 0) for c in M["compras"])
            x = ["Atraso"] + [f"Sem {i}" for i in range(1, 7)]
            y = [atraso] + list(sem)
            fig = go.Figure(go.Bar(x=x, y=y, marker_color=[MAL] + [MARINO] * 6,
                                   text=[f"${v / 1000:,.1f} k" for v in y], textposition="outside", cliponaxis=False,
                                   hovertemplate="%{x}<br>$%{y:,.2f} MXN<extra></extra>"))
            estilo(fig, "Costo del plan de compras por semana", 420, sub="Atraso = lo que debió liberarse antes del día 1")
            fig.update_yaxes(title="MXN", range=[0, max(y) * 1.2])
            mostrar(fig, "Definir", "MRP · compras por semana")

        with a:
            seguro(bom)
        with b:
            seguro(compras_semana)

        def mp_carrito():
            df = pd.DataFrame(M["materia_prima"]).sort_values("por_carrito")
            fig = go.Figure(go.Bar(x=df["por_carrito"], y=[f"{c} · {d}" for c, d in zip(df["codigo"], df["descripcion"])],
                                   orientation="h", marker_color=AQUA, text=df["por_carrito"].astype(int),
                                   textposition="outside", cliponaxis=False))
            estilo(fig, "Componentes por carrito", 80 + 24 * len(df), sub="Cantidad por unidad según la lista de materiales")
            fig.update_xaxes(title="Piezas por carrito", range=[0, df["por_carrito"].max() * 1.2])
            mostrar(fig, "Definir", "MRP · componentes por carrito")
        seguro(mp_carrito)

        seccion("Plan de compras de materia prima")
        comp_df = pd.DataFrame([{"Código": c["codigo"], "Descripción": c["descripcion"], "Espera (días)": c["espera"],
                                 "Lote": c["lote"], "Disp. inicial": c["disp"], "Atraso": c["atraso"],
                                 **{f"Sem {i + 1}": v for i, v in enumerate(c["semanas"])}, "Total (u)": c["total"],
                                 "Precio": c["precio"], "Costo": c["costo"], "Acción": c["accion"]} for c in M["compras"]])
        tabla(comp_df, "Definir", "MRP · plan de compras", alto=380)
        seccion("Herramientas y consumibles")
        tabla(pd.DataFrame(M["herramientas"]).rename(columns={
            "codigo": "Código", "descripcion": "Descripción", "uso": "Uso", "cantidad": "Cantidad a pedir",
            "frecuencia": "Frecuencia", "precio": "Precio", "costo": "Costo"}), "Definir", "MRP · herramientas")
