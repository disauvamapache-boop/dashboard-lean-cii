"""Gráficas de control I-MR (individuales y rango móvil) calculadas en Python.

Constantes para subgrupos de 2 (rango móvil): d2 = 1.128, D4 = 3.267, E2 = 2.66.
Pruebas (como Minitab): 1 = punto fuera de ±3σ · 2 = 9 puntos seguidos del mismo lado de la línea central.
"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

D2, D4 = 1.128, 3.267


def imr(valores) -> dict:
    x = np.asarray(valores, dtype=float)
    mr = np.abs(np.diff(x))
    mrb = mr.mean() if len(mr) else np.nan
    media = x.mean()
    s = mrb / D2
    lcs, lci = media + 3 * s, media - 3 * s
    fuera = (x > lcs) | (x < lci)
    lado = np.sign(x - media)
    racha = np.zeros(len(x), bool)
    for i in range(8, len(x)):
        v = lado[i - 8:i + 1]
        if abs(v.sum()) == 9:
            racha[i - 8:i + 1] = True
    return dict(x=x, mr=mr, media=media, mrb=mrb, s=s, lcs=lcs, lci=lci, lcs_mr=D4 * mrb, fuera=fuera, racha=racha,
                fuera_mr=mr > D4 * mrb, s_lp=x.std(ddof=1))


def figura(etiquetas, valores, color, specs=None, yrango=None, alto=560):
    """Devuelve (figura, estadísticos). specs = (LEI, LES) opcional."""
    r = imr(valores)
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[.66, .34], vertical_spacing=.08,
                        subplot_titles=("Individuales (I)", "Rango móvil (MR)"))
    alerta = r["fuera"] | r["racha"]
    col = ["#dc3c3d" if a else color for a in alerta]
    fig.add_scatter(x=etiquetas, y=r["x"], mode="lines+markers", line=dict(color=color, width=2),
                    marker=dict(size=10, color=col, line=dict(color="white", width=1.5)), name="Tiempo de ciclo",
                    hovertemplate="%{x}: %{y:.2f} s<extra></extra>", row=1, col=1)
    for y, t, c, d in ((r["lcs"], "LCS", "#dc3c3d", "dash"), (r["media"], "X̄", "#006c10", "solid"),
                       (r["lci"], "LCI", "#dc3c3d", "dash")):
        fig.add_hline(y=y, line=dict(color=c, dash=d, width=1.6), row=1, col=1,
                      annotation_text=f"<b>{t} = {y:.2f}</b>", annotation_position="right",
                      annotation_font=dict(color=c, size=11))
    if specs:
        for y, t in zip(specs, ("LEI", "LES")):
            if y is not None:
                fig.add_hline(y=y, line=dict(color="#f8802a", dash="dot", width=1.6), row=1, col=1,
                              annotation_text=f"{t} {y:g}", annotation_position="left",
                              annotation_font=dict(color="#f8802a", size=11))
    mr_x = etiquetas[1:]
    fig.add_scatter(x=mr_x, y=r["mr"], mode="lines+markers", line=dict(color="#8a93a3", width=1.6),
                    marker=dict(size=7, color=["#dc3c3d" if f else "#8a93a3" for f in r["fuera_mr"]]), name="MR",
                    hovertemplate="%{x}: MR %{y:.2f} s<extra></extra>", row=2, col=1)
    for y, t, c, d in ((r["lcs_mr"], "LCS", "#dc3c3d", "dash"), (r["mrb"], "MR̄", "#006c10", "solid")):
        fig.add_hline(y=y, line=dict(color=c, dash=d, width=1.4), row=2, col=1,
                      annotation_text=f"<b>{t} = {y:.2f}</b>", annotation_position="right",
                      annotation_font=dict(color=c, size=11))
    fig.add_hline(y=0, line=dict(color="#dc3c3d", dash="dash", width=1), row=2, col=1)
    if yrango:
        fig.update_yaxes(range=yrango, row=1, col=1)
    fig.update_yaxes(title="s", row=1, col=1)
    fig.update_xaxes(tickangle=-60, row=2, col=1)
    fig.update_layout(showlegend=False, height=alto, margin=dict(r=120))
    return fig, r


def serie_am():
    from paginas import datos_fases as D
    et = [f"C{i:02d}" for i in range(1, len(D.CICLO_AM) + 1)]
    return et, [v for _, _, v in D.CICLO_AM]


def serie_dm():
    """Tiempo de ciclo de E3 por carro, leído en vivo del Google Sheet. Devuelve (etiquetas, valores, hora, error)."""
    import datos
    import procesamiento as pr
    BYTES, HORA, _, err = datos.obtener_bytes()
    if err:
        return [], [], HORA, err
    _, R, _ = datos.procesar(BYTES, pr.TAKT_S, pr.DIST_TRANSPORTE_CM, pr.JORNADA_PLAN_S, ())
    c = R["ciclos"]
    c = c[c["Estación"] == "E3"].sort_values("Ciclo")
    return [f"C{int(n):02d}" for n in c["Ciclo"]], c["Tiempo de ciclo (s)"].round(2).tolist(), HORA, None
