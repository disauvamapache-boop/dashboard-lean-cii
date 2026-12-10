"""RESUMEN DMAIC — proceso antes de la mejora, después de la mejora y comparativo contra la meta de cada CTQ."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import datos
import procesamiento as pr
from ui import (AMBAR_MARCA, AQUA, BIEN, C_EST, GRIS, MAL, MARINO, NARANJA_MARCA, RAIZ, TINTA2, VINO, e, estilo, kgrid,
                kpi, mini_hero, mostrar, seccion, secciones, seguro)

OPC = ["⏪ Antes de la mejora", "⏩ Después de la mejora", "⚖️ Comparativo vs meta"]

# =============================================================================
# LÍNEA BASE (ANTES) — fuente: Project Charter, VSM y A3 (fases Definir y Medir).
# Cuando lleguen los entregables de Medir se completan los "None".
# =============================================================================
ANTES = {
    "scrap": (94.44, "E6: 17 de 18 carros (VSM)"),
    "conformes_h": (0.2 / 0.75, "0.2 carritos buenos/día en jornada de 45 min (VSM)"),
    "carros_h": (None, "Pendiente (Medir)"),
    "cumplimiento": (100 / 18, "1 de 18 carros sin scrap (VSM)"),
    "distancia": (None, "Pendiente (Medir)"),
    "desviacion": (None, "Pendiente (Medir)"),
    "carga_cuello": (100 * 691.86 / 540, "E5: 691.86 s vs takt 540 s (VSM)"),
    "ppk": (-0.13, "Tiempo de ciclo, LSE = 540 s (Charter)"),
    "ppm": (708997.5, "Ciclos > 540 s, largo plazo (Charter)"),
    "fabricacion": (3060.94, "TVA del VSM"),
    "estaciones": (6, "Kitting + 6 estaciones"),
}
TAKT_ANTES = 540


def despues(R: dict, takt: float) -> dict:
    p = R["pruebas"]
    cyc = R["ciclos"][R["ciclos"]["Estación"].isin(["E1", "E2", "E3"])]["Tiempo de ciclo (s)"].dropna()
    cr = R["ciclo_resumen"].set_index("Estación")
    cb = R["cuello_botella"]
    out = {
        "scrap": (R["scrap"]["pct"], f"{R['scrap']['piezas']} no conformes de {R['produccion']['Probadas']}"),
        "conformes_h": (R["productividad_conformes"], f"{R['produccion']['Conformes']} conformes en {R['horas_total']:.2f} h"),
        "carros_h": (R["productividad"], f"{R['produccion']['Inspeccionadas (E4)']} carros en {R['horas_total']:.2f} h"),
        "cumplimiento": (100 * R["produccion"]["Conformes"] / max(R["produccion"]["Probadas"], 1), "CUMPLE = SÍ en E4 Pruebas"),
        "carga_cuello": (cr.loc[cb, "% del takt"], f"{cb}: {cr.loc[cb, 'Media']:.1f} s vs takt {takt:.0f} s"),
        "ppk": ((takt - cyc.mean()) / (3 * cyc.std(ddof=1)) if len(cyc) > 1 else np.nan,
                f"Ciclos E1–E3, LSE = takt {takt:.0f} s"),
        "ppm": (1e6 * (cyc > takt).mean() if len(cyc) else np.nan, f"Ciclos E1–E3 > {takt:.0f} s"),
        "fabricacion": (R["lead_time"]["Tiempo de fabricación (s)"].mean(), "Trabajo neto medio por carro (E1–E4)"),
        "estaciones": (4, "3 de ensamble + 1 de inspección y empaque"),
    }
    if not p.empty:
        out["distancia"] = (100 * p["Distancia (cm)"].between(pr.LEI_DIST, pr.LES_DIST).mean(), "195 ≤ distancia ≤ 205 cm")
        out["desviacion"] = (100 * (p["Desviación (cm)"].abs() <= pr.LIM_DESV).mean(), "|desviación| ≤ 5 cm")
    return out


# indicador, clave, meta (texto), meta (valor), dirección ('menor'/'mayor'/'igual'), unidad, decimales
FILAS = [
    ("Scrap", "scrap", "≤ 5 %", 5, "menor", "%", 1),
    ("Productividad de carros conformes", "conformes_h", "≥ 5 pz/h", 5, "mayor", "pz/h", 2),
    ("Productividad total", "carros_h", "≥ 5 pz/h", 5, "mayor", "pz/h", 2),
    ("Cumplimiento de CTQ's de producto", "cumplimiento", "100 %", 100, "mayor", "%", 1),
    ("Distancia 200 ± 5 cm (en especificación)", "distancia", "100 %", 100, "mayor", "%", 1),
    ("Desviación lateral ≤ 5 cm (en especificación)", "desviacion", "100 %", 100, "mayor", "%", 1),
    ("Carga del cuello de botella", "carga_cuello", "≤ 100 % del takt", 100, "menor", "% takt", 0),
    ("Capacidad del tiempo de ciclo (Ppk)", "ppk", "≥ 1.33", 1.33, "mayor", "", 2),
    ("Defectos del proceso (ciclos > takt)", "ppm", "3.4 PPM (6σ)", 3.4, "menor", "PPM", 0),
    ("Tiempo de fabricación por carro", "fabricacion", "Reducir", None, "menor", "s", 1),
    ("Estaciones de trabajo", "estaciones", "6 (CTQ del cliente)", 6, "igual", "", 0),
]


def estado(antes, desp, meta, dire):
    if desp is None or (isinstance(desp, float) and not np.isfinite(desp)):
        return "na", "⚪ Sin dato"
    if dire == "igual":
        return ("ok", "✅ Cumple") if desp == meta else ("mal", "🔴 No cumple la meta")
    if meta is not None and ((desp <= meta) if dire == "menor" else (desp >= meta)):
        return "ok", "✅ Cumple la meta"
    if antes is None:
        return "mal", "🔴 Fuera de meta"
    mejor = desp < antes if dire == "menor" else desp > antes
    if mejor:
        return "mej", "🟡 Mejoró, sin alcanzar la meta" if meta is not None else "✅ Mejoró"
    return "mal", "🔴 Se alejó de la meta"


def avance(antes, desp, meta, dire):
    if antes is None or desp is None or meta is None or dire == "igual" or antes == meta:
        return None
    if not np.isfinite(desp):
        return None
    return float(np.clip(100 * (antes - desp) / (antes - meta), -100, 150))


def fmt(v, dec, uni):
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "—"
    return f"{v:,.{dec}f} {uni}".strip()


def tabla_comparativa(A, Dp):
    filas = []
    for nom, k, mt, mv, dire, uni, dec in FILAS:
        a, at = A.get(k, (None, ""))
        d, dt = Dp.get(k, (None, ""))
        cl, txt = estado(a, d, mv, dire)
        filas.append({"Indicador": nom, "Meta": mt, "Antes": fmt(a, dec, uni), "Fuente antes": at,
                      "Después": fmt(d, dec, uni), "Fuente después": dt, "Estado": txt, "_c": cl,
                      "Avance": avance(a, d, mv, dire)})
    return pd.DataFrame(filas)


def render():
    mini_hero("Resumen de la metodología DMAIC", "¿Cuánto cambió nuestro proceso?",
              "Compara el proceso antes de la mejora (línea base de Definir y Medir) contra la semana de producción con "
              "mejoras (datos en vivo), y mide el avance hacia la meta de cada CTQ.")
    BYTES, HORA, FUENTE, err = datos.obtener_bytes()
    R = None
    if not err:
        _, R, _ = datos.procesar(BYTES, pr.TAKT_S, pr.DIST_TRANSPORTE_CM, pr.JORNADA_PLAN_S, ())
    Dp = despues(R, pr.TAKT_S) if R else {}
    A = ANTES
    SEC = secciones("resumen", OPC)

    if SEC == OPC[0]:
        kgrid(kpi("Scrap", f"{A['scrap'][0]:.2f}", "%", A["scrap"][1], ("alerta", "Meta ≤ 5 %"), MAL),
              kpi("Carros buenos por hora", f"{A['conformes_h'][0]:.2f}", "pz/h", A["conformes_h"][1], ("alerta", "Meta ≥ 5"), NARANJA_MARCA),
              kpi("Cuello de botella", "E5", "", A["carga_cuello"][1], ("alerta", f"{A['carga_cuello'][0]:.0f} % del takt"), VINO),
              kpi("Capacidad (Ppk)", f"{A['ppk'][0]:.2f}", "", A["ppk"][1], ("alerta", "Meta ≥ 1.33"), MARINO),
              kpi("Defectos del proceso", f"{A['ppm'][0]:,.0f}", "PPM", A["ppm"][1], None, AMBAR_MARCA),
              kpi("Lead time", "9.73", "días", "VSM (incluye inventarios entre estaciones)", None, AQUA))
        try:
            V = json.loads((RAIZ / "fases" / "definir.json").read_text(encoding="utf-8"))["vsm"]
            est = pd.DataFrame(V["estaciones"])

            def tc_antes():
                fig = go.Figure(go.Bar(x=[x.replace("Estación ", "E") for x in est["estacion"]], y=est["tc"],
                                       marker_color=[MAL if v > TAKT_ANTES else MARINO for v in est["tc"]],
                                       text=[f"<b>{v:.0f} s</b>" for v in est["tc"]], textposition="inside",
                                       insidetextanchor="start", textfont=dict(color="white")))
                fig.add_hline(y=TAKT_ANTES, line=dict(color=MAL, dash="dash", width=2), annotation_text="<b>Takt 540 s</b>",
                              annotation_position="top left", annotation_font=dict(color=MAL),
                              annotation_bgcolor="rgba(255,255,255,.85)")
                estilo(fig, "Antes: tiempo de ciclo por estación (6 estaciones)", 400, sub="Fuente: VSM · rojo = supera el takt")
                fig.update_yaxes(title="Segundos")
                mostrar(fig, "Resumen DMAIC", "Antes · TC por estación")
            seguro(tc_antes)
        except Exception:  # noqa: BLE001
            pass

    elif SEC == OPC[1]:
        if not R:
            st.error(f"No pude leer el Google Sheet: {err}")
            return
        cb = R["cuello_botella"]
        kgrid(kpi("Scrap", f"{Dp['scrap'][0]:.2f}", "%", Dp["scrap"][1], ("alerta", "Meta ≤ 5 %") if Dp["scrap"][0] > 5 else ("ok", "Cumple"), MAL),
              kpi("Carros buenos por hora", f"{Dp['conformes_h'][0]:.2f}", "pz/h", Dp["conformes_h"][1],
                  ("ok", "Cumple") if Dp["conformes_h"][0] >= 5 else ("alerta", "Meta ≥ 5"), NARANJA_MARCA),
              kpi("Cuello de botella", cb, "", Dp["carga_cuello"][1], ("alerta", f"{Dp['carga_cuello'][0]:.0f} % del takt"), VINO),
              kpi("Capacidad (Ppk)", f"{Dp['ppk'][0]:.2f}", "", Dp["ppk"][1], ("alerta", "Meta ≥ 1.33") if Dp["ppk"][0] < 1.33 else ("ok", "Cumple"), MARINO),
              kpi("Defectos del proceso", f"{Dp['ppm'][0]:,.0f}", "PPM", Dp["ppm"][1], None, AMBAR_MARCA),
              kpi("Lead time por carro", f"{R['lead_time']['Lead time (s)'].mean() / 60:.1f}", "min", "Dentro del turno, de la 1.ª operación a E4", None, AQUA))
        r = R["ciclo_resumen"]

        def tc_despues():
            fig = go.Figure(go.Bar(x=r["Estación"], y=r["Media"], marker_color=[C_EST[x] for x in r["Estación"]],
                                   text=[f"<b>{v:.0f} s</b>" for v in r["Media"]], textposition="inside",
                                   insidetextanchor="start", textfont=dict(color="white")))
            fig.add_hline(y=pr.TAKT_S, line=dict(color=MAL, dash="dash", width=2), annotation_text=f"<b>Takt {pr.TAKT_S:.0f} s</b>",
                          annotation_position="top left", annotation_font=dict(color=MAL),
                          annotation_bgcolor="rgba(255,255,255,.85)")
            estilo(fig, "Después: tiempo de ciclo promedio por estación (3 + inspección)", 400,
                   sub=f"Fuente: Google Sheet en vivo · {HORA}")
            fig.update_yaxes(title="Segundos")
            mostrar(fig, "Resumen DMAIC", "Después · TC por estación")
        seguro(tc_despues)

    else:
        if not R:
            st.error(f"No pude leer el Google Sheet: {err}")
            return
        T = tabla_comparativa(A, Dp)
        n_ok, n_mej, n_mal = (T["_c"] == "ok").sum(), (T["_c"] == "mej").sum(), (T["_c"] == "mal").sum()
        kgrid(kpi("Cumplen la meta", int(n_ok), f"de {len(T)}", "Indicadores en meta después de la mejora", ("ok", "✅"), BIEN),
              kpi("Mejoraron", int(n_mej), "", "Avanzaron, pero aún fuera de meta", ("neutro", "🟡"), AMBAR_MARCA),
              kpi("Se alejaron / no cumplen", int(n_mal), "", "Requieren acción en Controlar o un nuevo ciclo DMAIC",
                  ("alerta", "🔴"), MAL))
        clase = {"ok": "b-ok", "mej": "b-mej", "mal": "b-mal", "na": "b-na"}
        filas = "".join(
            f"<tr><td><b>{e(r.Indicador)}</b></td><td>{e(r.Meta)}</td><td>{e(r.Antes)}<div class='res-busq'>{e(r._4)}</div></td>"
            f"<td>{e(r.Después)}<div class='res-busq'>{e(r._6)}</div></td>"
            f"<td><span class='badge {clase[r._8]}'>{e(r.Estado)}</span></td></tr>"
            for r in T.itertuples())
        st.markdown(f"""<style>.cmp {{width:100%;border-collapse:separate;border-spacing:0;background:white;border:1px solid #e3e7ef;
            border-radius:14px;overflow:hidden;font-size:.9rem}} .cmp th {{background:{MARINO};color:white;text-align:left;padding:10px}}
            .cmp td {{padding:9px 10px;border-top:1px solid #eef1f5;vertical-align:top}} .cmp tr:hover td {{background:#f7f9fc}}</style>
            <table class="cmp"><tr><th>Indicador</th><th>Meta</th><th>Antes</th><th>Después</th><th>Estado</th></tr>{filas}</table>""",
                    unsafe_allow_html=True)

        def avance_graf():
            t = T.dropna(subset=["Avance"]).iloc[::-1]
            col = {"ok": BIEN, "mej": AMBAR_MARCA, "mal": MAL, "na": GRIS}
            fig = go.Figure(go.Bar(x=t["Avance"], y=t["Indicador"], orientation="h", marker_color=[col[c] for c in t["_c"]],
                                   text=[f"{v:.0f} %" for v in t["Avance"]], textposition="outside", cliponaxis=False,
                                   hovertemplate="%{y}<br>Avance: %{x:.1f} %<extra></extra>"))
            fig.add_vline(x=100, line=dict(color=BIEN, dash="dash", width=2), annotation_text="<b>Meta</b>",
                          annotation_font=dict(color=BIEN))
            fig.add_vline(x=0, line=dict(color=TINTA2, width=1))
            estilo(fig, "Avance hacia la meta", 80 + 46 * len(t),
                   sub="0 % = igual que antes · 100 % = meta alcanzada · negativo = se alejó")
            fig.update_xaxes(title="% del camino recorrido hacia la meta", range=[-110, 165])
            mostrar(fig, "Resumen DMAIC", "Avance hacia la meta")
        seccion("¿Qué tanto avanzamos?")
        seguro(avance_graf)
        st.markdown('<div class="nota">ℹ️ Antes: línea de 6 estaciones con takt 540 s (VSM, Charter, A3). Después: línea '
                    'rebalanceada de 3 estaciones + inspección con takt 360 s (Google Sheet en vivo). El lead time no se '
                    'compara porque el VSM incluye días de inventario y el registro actual mide minutos dentro del turno.</div>',
                    unsafe_allow_html=True)
