"""
Motor de cálculo — Dashboard Lean · Fase ANALIZAR
Columbia Improvement Industry · Smart Motion Vehicle

Lee el libro de Google Sheets (exportado como .xlsx) con las pestañas:
  Estación 1, Estación 2, Estación 3, Estacion 4, E4 Pruebas, Métricas Lean
y calcula TODAS las métricas solicitadas en la fase de Análisis.

Reglas del proceso (confirmadas por el equipo):
  • "Número de ciclo" = número de carrito (el mismo n en las Estaciones 1, 2 y 3).
  • En la Estación 4 el ciclo se reinicia cada día; cada bloque (día, ciclo) en orden
    es un carrito consecutivo: C01, C02, … (coincide con E4 Pruebas).
  • VA = fabricación y ensambles (E1–E3). NVA = esperas, transportes, inspección y empaque.
  • WIP confiable = el registrado en "Observaciones" (texto que empieza con "WIP:").
  • Los no conformes se programan a retrabajo; en la semana no se ejecutó el retrabajo.
"""
from __future__ import annotations

import io
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date, datetime, time

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Parámetros del proceso (se pueden cambiar desde la app)
# ---------------------------------------------------------------------------
TAKT_S = 720.0                # takt time del VSM de la semana 3 (s)
DIST_TRANSPORTE_CM = 115.0    # distancia de cada transporte mesa ↔ rampa (cm)
JORNADA_PLAN_S = 3600.0       # jornada planeada (s)
LEI_DIST, LES_DIST = 195.0, 205.0
LIM_DESV = 5.0

OPS_INSPECCION = ["pesado", "colocado carrito", "colocado laser", "flexometro"]
OPS_EMPAQUE = ["preparar empaque", "empacar carro", "cerrar empaque"]


# ---------------------------------------------------------------------------
# Utilidades de limpieza
# ---------------------------------------------------------------------------
def norm(s) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", s).strip().lower()


@dataclass
class Bitacora:
    """Registro de correcciones automáticas para la pestaña 'Calidad de datos'."""
    filas: list = field(default_factory=list)

    def add(self, hoja, columna, original, corregido, motivo):
        self.filas.append({"Pestaña": hoja, "Columna": columna, "Valor en el Sheet": str(original),
                           "Valor usado": corregido, "Motivo": motivo})

    def df(self):
        return pd.DataFrame(self.filas, columns=["Pestaña", "Columna", "Valor en el Sheet", "Valor usado", "Motivo"])


def num(v, hoja="", col="", bit: Bitacora | None = None):
    """Número robusto. Google Sheets convierte a veces '24.8' en la fecha 24/ago:
    esas fechas se decodifican como día.mes → 24.8."""
    if v is None or v == "":
        return np.nan
    if isinstance(v, bool):
        return float(v)
    if isinstance(v, (int, float, np.integer, np.floating)):
        return float(v)
    if isinstance(v, (datetime, date)):
        val = float(f"{v.day}.{v.month}")
        if bit is not None:
            bit.add(hoja, col, v.strftime("%d/%m/%Y"), val, "Número guardado como fecha (formato d.m)")
        return val
    s = str(v).strip().replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return np.nan


def segundos(v):
    """Hora del día → segundos desde medianoche (acepta time, datetime o texto 12:30:00 PM)."""
    if v is None or v == "":
        return np.nan
    if isinstance(v, datetime):
        v = v.time()
    if isinstance(v, time):
        return v.hour * 3600 + v.minute * 60 + v.second + v.microsecond / 1e6
    s = str(v).strip()
    for f in ("%I:%M:%S %p", "%H:%M:%S", "%I:%M %p", "%H:%M"):
        try:
            t = datetime.strptime(s, f).time()
            return t.hour * 3600 + t.minute * 60 + t.second
        except ValueError:
            pass
    return np.nan  # p. ej. '58:08.7' (cronómetro mm:ss) no es hora del día


def hhmm(seg):
    if not np.isfinite(seg):
        return "—"
    seg = int(round(seg))
    return f"{seg // 3600:02d}:{seg % 3600 // 60:02d}:{seg % 60:02d}"


def _hoja(wb, *claves):
    for ws in wb.worksheets:
        n = norm(ws.title)
        if all(c in n for c in claves):
            return ws
    return None


def _tabla(ws) -> tuple[list[str], list[tuple]]:
    filas = list(ws.iter_rows(values_only=True))
    if not filas:
        return [], []
    enc = [str(h).strip() if h not in (None, "") else "" for h in filas[0]]
    datos = [f for f in filas[1:] if any(v not in (None, "") for v in f)]
    return enc, datos


def _col(enc, *claves):
    for i, h in enumerate(enc):
        n = norm(h)
        if h and all(c in n for c in claves):
            return i
    return None


# ---------------------------------------------------------------------------
# Carga
# ---------------------------------------------------------------------------
def cargar(fuente) -> dict:
    """fuente: bytes del .xlsx, ruta o archivo. Devuelve dict con DataFrames limpios."""
    import openpyxl
    if isinstance(fuente, (bytes, bytearray)):
        fuente = io.BytesIO(fuente)
    wb = openpyxl.load_workbook(fuente, data_only=True, read_only=False)
    bit = Bitacora()

    # ---- Estaciones 1, 2 y 3 ------------------------------------------------
    regs = []
    for k in (1, 2, 3):
        ws = _hoja(wb, "estacion", str(k))
        if ws is None or "4" in norm(ws.title):
            continue
        enc, datos = _tabla(ws)
        c = {n: _col(enc, *n.split("|")) for n in [
            "dia", "fecha", "turno", "numero|ciclo", "nombre|operacion", "hora inicio|operacion",
            "hora fin|operacion", "tiempo operacion", "tipo de ciclo", "hora inicio|espera",
            "hora fin|espera", "tiempo espera", "tiempo transporte", "tiempo neto operacion",
            "detalle|espera", "observaciones"]}
        for f in datos:
            g = lambda n: f[c[n]] if c[n] is not None and c[n] < len(f) else None  # noqa: E731
            if g("dia") in (None, ""):
                continue
            regs.append({
                "Estación": f"E{k}",
                "Día": int(num(g("dia"))),
                "Fecha": g("fecha") if isinstance(g("fecha"), (datetime, date)) else None,
                "Ciclo": num(g("numero|ciclo")),
                "Operación": str(g("nombre|operacion") or "").strip(),
                "Inicio": segundos(g("hora inicio|operacion")),
                "Fin": segundos(g("hora fin|operacion")),
                "T. operación": num(g("tiempo operacion"), ws.title, "Tiempo operación (s)", bit),
                "Tipo de ciclo": str(g("tipo de ciclo") or "").strip(),
                "Inicio espera": segundos(g("hora inicio|espera")),
                "Fin espera": segundos(g("hora fin|espera")),
                "T. espera": num(g("tiempo espera"), ws.title, "Tiempo espera (s)", bit),
                "T. transporte": num(g("tiempo transporte"), ws.title, "Tiempo transporte (s)", bit),
                "T. neto": num(g("tiempo neto operacion"), ws.title, "Tiempo neto operación (s)", bit),
                "Detalle": " · ".join(str(x).strip() for x in [g("detalle|espera"), g("observaciones")]
                                      if x not in (None, "")),
            })
    ops = pd.DataFrame(regs)
    ops["Es espera"] = ops["Operación"].map(norm).str.startswith("espera")
    ops.loc[ops["Es espera"], "T. neto"] = 0.0
    for col in ["T. espera", "T. transporte"]:
        ops[col] = ops[col].fillna(0.0)
    sin_neto = ops["T. neto"].isna() & ~ops["Es espera"]
    ops.loc[sin_neto, "T. neto"] = ops.loc[sin_neto, "T. operación"] - ops.loc[sin_neto, "T. espera"]

    # Fecha por día (las de E1–E3 son confiables)
    fechas = (ops.dropna(subset=["Fecha"]).groupby("Día")["Fecha"].first()
              .map(lambda d: d.date() if isinstance(d, datetime) else d).to_dict())

    # ---- Estación 4 (inspección, transporte, empaque) ----------------------
    ws4 = _hoja(wb, "estacion", "4")
    e4 = pd.DataFrame()
    if ws4 is not None:
        enc, datos = _tabla(ws4)
        c = {n: _col(enc, *n.split("|")) for n in [
            "dia", "numero|ciclo", "nombre|operacion", "tiempo operacion", "tipo de ciclo",
            "tiempo espera", "tiempo transporte", "tiempo neto", "observaciones"]}
        filas, carro, prev = [], 0, None
        for f in datos:
            g = lambda n: f[c[n]] if c[n] is not None and c[n] < len(f) else None  # noqa: E731
            if g("dia") in (None, ""):
                continue
            clave = (num(g("dia")), num(g("numero|ciclo")))
            if clave != prev:
                carro += 1
                prev = clave
            op = str(g("nombre|operacion") or "").strip()
            n_op = norm(op)
            if n_op.startswith("transporte"):
                cat = "Transporte"
            elif any(n_op.startswith(x) for x in OPS_EMPAQUE):
                cat = "Empaque"
            else:
                cat = "Inspección"
            t_op = num(g("tiempo operacion"), ws4.title, "Tiempo operación (s)", bit)
            t_tr = num(g("tiempo transporte"), ws4.title, "Tiempo transporte (s)", bit)
            filas.append({"Carro": carro, "Código": f"C{carro:02d}", "Día": int(clave[0]),
                          "Ciclo del día": clave[1], "Operación": op, "Categoría": cat,
                          "Tiempo (s)": t_tr if cat == "Transporte" else t_op,
                          "T. espera": num(g("tiempo espera"), ws4.title, "Tiempo espera (s)", bit),
                          "Observaciones": g("observaciones") or ""})
        e4 = pd.DataFrame(filas)
        e4["T. espera"] = e4["T. espera"].fillna(0.0)
        # Si el «Número de ciclo» ya es el número global del carro (1…40), se usa tal cual: así un bloque
        # partido o desordenado en la hoja no crea un carro de más.
        cic = pd.to_numeric(e4["Ciclo del día"], errors="coerce")
        if cic.notna().all() and cic.max() >= 20 and cic.nunique() >= 0.9 * e4["Carro"].nunique():
            e4["Carro"] = cic.astype(int)
            e4["Código"] = e4["Carro"].map(lambda n: f"C{n:02d}")

    # ---- E4 Pruebas (calidad del producto terminado) -----------------------
    wsp = _hoja(wb, "pruebas")
    pruebas = pd.DataFrame()
    if wsp is not None:
        enc, datos = _tabla(wsp)
        ic = {n: _col(enc, n) for n in ["codigo", "distancia", "desviacion", "tiempo", "peso", "cumple"]}
        filas = []
        for f in datos:
            cod = f[ic["codigo"]] if ic["codigo"] is not None else None
            if not cod or not re.match(r"^[Cc]\d+", str(cod).strip()):
                continue
            filas.append({
                "Código": str(cod).strip().upper(),
                "Distancia (cm)": num(f[ic["distancia"]], wsp.title, "DISTANCIA", bit),
                "Desviación (cm)": num(f[ic["desviacion"]], wsp.title, "DESVIACIÓN", bit),
                "Tiempo recorrido (s)": num(f[ic["tiempo"]], wsp.title, "TIEMPO", bit),
                "Peso (g)": num(f[ic["peso"]], wsp.title, "PESO (GR)", bit),
                "Cumple": norm(f[ic["cumple"]]).startswith("s") if ic["cumple"] is not None else np.nan,
            })
        pruebas = pd.DataFrame(filas)

    # ---- Métricas Lean (reabastecimiento) ----------------------------------
    wsm = _hoja(wb, "metricas")
    metricas = pd.DataFrame()
    if wsm is not None:
        enc, datos = _tabla(wsm)
        metricas = pd.DataFrame([list(f[:len(enc)]) for f in datos], columns=enc)
        metricas = metricas.loc[:, [c for c in metricas.columns if c]]
        if len(metricas.columns):
            metricas.iloc[:, 0] = metricas.iloc[:, 0].ffill()

    return {"ops": ops, "e4": e4, "pruebas": pruebas, "metricas": metricas,
            "fechas": fechas, "bitacora": bit.df()}


# ---------------------------------------------------------------------------
# Clasificación de defectos (a partir de Observaciones)
# ---------------------------------------------------------------------------
REGLAS_DEFECTO = [
    ("Tornillo corto (no embona)", ["tornillo corto"]),
    ("Tuerca defectuosa", ["tuerca defectuosa"]),
    ("Tuerca barrida", ["tuerca barrida"]),
    ("Atasco de tuerca", ["atasco de tuerca"]),
    ("Tuerca mal sujetada", ["tuerca mal sujetada"]),
    ("Atornillado en orificio equivocado", ["orificio equivocado"]),
    ("Pieza mal colocada / mal ensamblada", ["malposicionad", "mal colocad", "mal angulo", "mal ensamblad"]),
    ("Ajuste forzado con poka-yoke (torque)", ["torque", "pokayoke", "poka-yoke"]),
    ("Caída o deslizamiento de componentes", ["caida", "se cayeron", "resbala", "se sale"]),
    ("Selección de pieza incorrecta", ["piezas incorrectas", "pieza incorrecta"]),
    ("Retrabajo en proceso", ["retrabajo"]),
    ("Falta de material en kit", ["falta de material", "busqueda del eje"]),
]


def clasificar_defecto(texto: str) -> list[str]:
    t = norm(texto)
    return [cat for cat, claves in REGLAS_DEFECTO if any(k in t for k in claves)]


# ---------------------------------------------------------------------------
# WIP a partir de Observaciones
# ---------------------------------------------------------------------------
def piezas_wip(texto: str) -> int:
    t = norm(texto)
    if "wip" not in t:
        return 0
    t = t.split("wip", 1)[1].lstrip(": ")
    t = t.split(".")[0]  # solo la primera oración
    total = 0
    for item in re.split(r",| y ", t):
        if re.search(r"parte|ensamble|hilo|subensamble", item):
            m = re.search(r"(\d+)\s*(pz|piezas?)?\s*(de\s+)?(parte|ensamble|hilo|subensamble)", item)
            total += int(m.group(1)) if m else 1
    return total


# ---------------------------------------------------------------------------
# Cálculo de métricas
# ---------------------------------------------------------------------------
def calcular(d: dict, takt=TAKT_S, dist_cm=DIST_TRANSPORTE_CM, jornada_plan=JORNADA_PLAN_S) -> dict:
    ops, e4, pruebas = d["ops"].copy(), d["e4"].copy(), d["pruebas"].copy()
    fechas = d["fechas"]
    R: dict = {}

    # --- Jornadas reales (inicio/fin por día a partir de las horas registradas)
    marcas = pd.concat([
        ops[["Día", "Inicio"]].rename(columns={"Inicio": "t"}),
        ops[["Día", "Fin"]].rename(columns={"Fin": "t"}),
        ops[["Día", "Inicio espera"]].rename(columns={"Inicio espera": "t"}),
        ops[["Día", "Fin espera"]].rename(columns={"Fin espera": "t"}),
    ]).dropna()
    jor = marcas.groupby("Día")["t"].agg(Inicio="min", Fin="max").reset_index()
    jor["Duración real (s)"] = jor["Fin"] - jor["Inicio"]
    jor["Fecha"] = jor["Día"].map(fechas)
    jor["Jornada plan (s)"] = jornada_plan
    jor["Diferencia vs plan (min)"] = (jor["Duración real (s)"] - jornada_plan) / 60
    R["jornadas"] = jor
    ventana = {r.Día: (r.Inicio, r.Fin) for r in jor.itertuples()}
    horas_total = jor["Duración real (s)"].sum() / 3600

    # --- Tiempo de ciclo por estación y carro
    trabajo = ops[~ops["Es espera"]]
    ct123 = (ops.dropna(subset=["Ciclo"]).groupby(["Estación", "Ciclo"])
             .agg(**{"Tiempo de ciclo (s)": ("T. neto", "sum"), "Espera (s)": ("T. espera", "sum"),
                     "Día": ("Día", "first"), "Operaciones": ("Es espera", lambda s: int((~s).sum()))})
             .reset_index())
    ct123 = ct123[ct123["Operaciones"] > 0]
    carros_e3 = set(ct123.loc[ct123["Estación"] == "E3", "Ciclo"])
    carros_e4 = set(e4["Carro"].astype(float)) if not e4.empty else set()
    carros_validos = carros_e3 | carros_e4
    if carros_validos:  # E1 adelanta la Parte 7 del carro siguiente (kanban): se descarta el ciclo n+1 sin carro
        ct123 = ct123[ct123["Ciclo"].isin(carros_validos)]
    # día en que cada carro sale de E3 (fin de ensamble)
    dia_fin = (ops[(ops["Estación"] == "E3") & ops["Ciclo"].notna()].groupby("Ciclo")["Día"].max())
    ct4 = pd.DataFrame()
    if not e4.empty:
        # Se agrupa solo por carro: si un renglón trae otro «Día» por error, el carro no se parte en dos.
        ct4 = (e4.groupby(["Carro", "Código"])
               .apply(lambda g: pd.Series({
                   "Día": int(g["Día"].max()),
                   "Tiempo de ciclo (s)": g["Tiempo (s)"].sum(skipna=True),
                   "Inspección (s)": g.loc[g["Categoría"] == "Inspección", "Tiempo (s)"].sum(),
                   "Transporte (s)": g.loc[g["Categoría"] == "Transporte", "Tiempo (s)"].sum(),
                   "Empaque (s)": g.loc[g["Categoría"] == "Empaque", "Tiempo (s)"].sum(),
                   "Núm. transportes": int((g["Categoría"] == "Transporte").sum()),
                   "Empacado": bool((g["Categoría"] == "Empaque").any()),
                   "Espera (s)": g["T. espera"].sum()}), include_groups=False)
               .reset_index())
        ct4 = ct4.rename(columns={"Día": "Día (registro E4)"})
        ct4["Día"] = ct4["Carro"].map(dia_fin).fillna(ct4["Día (registro E4)"]).astype(int)
        ct = pd.concat([ct123, ct4.assign(Estación="E4", Ciclo=ct4["Carro"])[
            ["Estación", "Ciclo", "Tiempo de ciclo (s)", "Espera (s)", "Día"]]], ignore_index=True)
    else:
        ct = ct123
    R["ciclos"] = ct
    resumen = (ct.groupby("Estación")["Tiempo de ciclo (s)"]
               .agg(n="count", Media="mean", Desv="std", Mín="min", Máx="max").reset_index())
    resumen["% del takt"] = 100 * resumen["Media"] / takt
    resumen["Carros > takt"] = ct.groupby("Estación")["Tiempo de ciclo (s)"].apply(lambda s: int((s > takt).sum())).values
    R["ciclo_resumen"] = resumen
    R["cuello_botella"] = resumen.loc[resumen["Media"].idxmax(), "Estación"] if len(resumen) else "—"

    # --- Fabricación y lead time por carro
    carros = sorted(set(ct123.loc[ct123["Estación"] == "E3", "Ciclo"].astype(int)))
    filas = []
    for n in carros:
        todas = ops[ops["Ciclo"] == n]
        e3 = todas[todas["Estación"] == "E3"]
        ini = todas.dropna(subset=["Inicio"]).sort_values(["Día", "Inicio"]).head(1)
        fin_e3 = pd.concat([e3[["Día", "Fin"]].rename(columns={"Fin": "t"}),
                            e3[["Día", "Fin espera"]].rename(columns={"Fin espera": "t"})]).dropna()
        fin = fin_e3.sort_values(["Día", "t"]).tail(1)
        # Fabricación de un carro = su tiempo en E3 (cuello de botella, última estación de ensamble) + E4 (inspección
        # y empaque). E1 y E2 trabajan en paralelo con E3 en carros posteriores, por eso no se suman.
        fab = ct123.loc[(ct123["Ciclo"] == n) & (ct123["Estación"] == "E3"), "Tiempo de ciclo (s)"].sum()
        c4 = ct4.loc[ct4["Carro"] == n] if not ct4.empty else pd.DataFrame()
        t4 = float(c4["Tiempo de ciclo (s)"].sum()) if len(c4) else 0.0
        w4 = float(c4["Espera (s)"].sum()) if len(c4) else 0.0
        lt = np.nan
        if len(ini) and len(fin):
            d0, t0 = int(ini["Día"].iloc[0]), float(ini["Inicio"].iloc[0])
            d1, t1 = int(fin["Día"].iloc[0]), float(fin["t"].iloc[0])
            lt = 0.0
            for dia in range(d0, d1 + 1):
                if dia not in ventana:
                    continue
                a, b = ventana[dia]
                a = t0 if dia == d0 else a
                b = t1 if dia == d1 else b
                lt += max(0.0, b - a)
            lt += t4  # tras salir de E3 el carro pasa directo a inspección (E4 esperaba al carro)
        filas.append({"Carro": n, "Código": f"C{n:02d}", "Día inicio": int(ini["Día"].iloc[0]) if len(ini) else np.nan,
                      "Día fin E3": int(fin["Día"].iloc[0]) if len(fin) else np.nan,
                      "Tiempo de fabricación (s)": fab + t4, "Lead time (s)": lt, "Estación de inicio": ini["Estación"].iloc[0] if len(ini) else ""})
    lt_df = pd.DataFrame(filas)
    lt_df["Cruza jornada"] = lt_df["Día inicio"] != lt_df["Día fin E3"]
    R["lead_time"] = lt_df

    # --- Esperas clasificadas
    esp = ops[(ops["T. espera"] > 0) | ops["Es espera"] | ops["Tipo de ciclo"].map(norm).str.contains("espera|interrump")].copy()

    def causa_espera(r):
        t = norm(r["Detalle"] + " " + r["Tipo de ciclo"] + " " + r["Operación"])
        if "falta de material" in t or "busqueda" in t or "kit" in t:
            return "Abastecimiento: búsqueda de material en kit"
        if "espera de parte" in t or "esperando parte" in t:
            return "Abastecimiento: espera de Parte 4 y 5 (E1 → E2)"
        if "interrump" in t or "interrupcion" in t:
            return "Paro no programado (interrupción)"
        return "Otra espera"
    esp["Causa"] = esp.apply(causa_espera, axis=1)
    esp["Medida"] = esp["T. espera"] > 0
    if not e4.empty:
        e4w = e4[e4["T. espera"] > 0]
        esp = pd.concat([esp, pd.DataFrame({
            "Estación": "E4", "Día": e4w["Día"], "Ciclo": e4w["Carro"], "Operación": e4w["Operación"],
            "T. espera": e4w["T. espera"], "Causa": "Espera de carro de E3 (inanición de E4)",
            "Detalle": "", "Medida": True})], ignore_index=True)
    R["esperas"] = esp[["Estación", "Día", "Ciclo", "Operación", "Causa", "T. espera", "Medida", "Detalle"]]

    # --- Paros
    paros_np = esp[esp["Causa"].isin(["Paro no programado (interrupción)",
                                      "Abastecimiento: búsqueda de material en kit"])].copy()
    paros_np["Tipo de paro"] = "No programado"
    paros_np["Causa detallada"] = paros_np["Detalle"].replace("", "Sin causa registrada")
    paros_np.loc[paros_np["Causa"].str.startswith("Abastecimiento"), "Causa detallada"] = "Falta de material (eje) en el kit"
    paros_prog = jor.assign(**{"Estación": "Línea", "Tipo de paro": "Programado",
                               "Causa detallada": "Fin de jornada (paro de turno)",
                               "T. espera": np.nan, "Ciclo": np.nan, "Medida": False})
    R["paros"] = pd.concat([
        paros_np[["Tipo de paro", "Estación", "Día", "Ciclo", "Causa detallada", "T. espera", "Medida"]],
        paros_prog[["Tipo de paro", "Estación", "Día", "Ciclo", "Causa detallada", "T. espera", "Medida"]],
    ], ignore_index=True).rename(columns={"T. espera": "Duración (s)"})

    # --- Producción
    e1 = ops[ops["Estación"] == "E1"]
    iniciados = int(e1[e1["Operación"].map(norm).isin(["parte 4", "parte 5"])]["Ciclo"].nunique())
    e3ops = ops[ops["Estación"] == "E3"]
    term_e3 = int(e3ops.loc[e3ops["Operación"].map(norm) == "hilo", "Ciclo"].nunique())
    inspeccionados = int(ct4["Carro"].nunique()) if not ct4.empty else 0
    if not ct4.empty and not pruebas.empty:  # solo carros que también tienen prueba en «E4 Pruebas»
        inspeccionados = int(ct4.loc[ct4["Código"].isin(set(pruebas["Código"])), "Carro"].nunique()) or inspeccionados
    conformes = int(pruebas["Cumple"].sum()) if not pruebas.empty else 0
    probados = int(pruebas["Cumple"].notna().sum()) if not pruebas.empty else 0
    empacados = int(ct4["Empacado"].sum()) if not ct4.empty else 0
    R["produccion"] = {"Iniciadas": iniciados, "Terminadas (salen de E3)": term_e3,
                       "Inspeccionadas (E4)": inspeccionados, "Probadas": probados,
                       "Conformes": conformes, "No conformes": probados - conformes,
                       "Empacadas (registro)": empacados}
    # por día
    ini_d = (ops[ops["Ciclo"].isin(carros_validos) & ~ops["Es espera"]].groupby("Ciclo")["Día"].min()
             .value_counts())
    ter_d = dia_fin.value_counts()
    if not ct4.empty and not pruebas.empty:
        ct4 = ct4.merge(pruebas[["Código", "Cumple"]], on="Código", how="left")
    ins_d = ct4.groupby("Día")["Carro"].nunique() if not ct4.empty else pd.Series(dtype=float)
    con_d = ct4.groupby("Día")["Cumple"].sum() if "Cumple" in ct4 else pd.Series(dtype=float)
    prod_d = pd.DataFrame({"Iniciadas": ini_d, "Terminadas E3": ter_d, "Inspeccionadas E4": ins_d,
                           "Conformes": con_d}).fillna(0).astype(int).reset_index().rename(columns={"index": "Día"})
    prod_d = prod_d.merge(jor[["Día", "Duración real (s)"]], on="Día", how="left")
    prod_d["Horas reales"] = prod_d["Duración real (s)"] / 3600
    prod_d["Productividad (carros/h)"] = prod_d["Inspeccionadas E4"] / prod_d["Horas reales"]
    prod_d["Productividad conformes (carros/h)"] = prod_d["Conformes"] / prod_d["Horas reales"]
    R["produccion_dia"] = prod_d
    R["horas_total"] = horas_total
    R["productividad"] = inspeccionados / horas_total if horas_total else np.nan
    R["productividad_conformes"] = conformes / horas_total if horas_total else np.nan
    R["capacidad_takt"] = 3600 / takt
    R["ritmo_salida_s"] = horas_total * 3600 / inspeccionados if inspeccionados else np.nan
    # por estación (carros/h de trabajo registrado)
    pe = ct.groupby("Estación").agg(Carros=("Ciclo", "nunique")).reset_index()
    pe["Productividad (carros/h)"] = pe["Carros"] / horas_total
    pe["Capacidad teórica (carros/h)"] = 3600 / ct.groupby("Estación")["Tiempo de ciclo (s)"].mean().values
    R["productividad_estacion"] = pe

    # --- WIP (desde Observaciones)
    wip = ops[ops["Detalle"].map(norm).str.contains("wip")].copy()
    wip["Piezas WIP"] = wip["Detalle"].map(piezas_wip)
    wip["Descripción"] = wip["Detalle"].str.replace(r"(?i)^.*?wip:\s*", "", regex=True)
    R["wip"] = wip[["Estación", "Día", "Ciclo", "Operación", "Descripción", "Piezas WIP"]].reset_index(drop=True)
    R["wip_dia"] = wip.groupby("Día")["Piezas WIP"].sum().reindex(sorted(ops["Día"].unique()), fill_value=0)

    # --- Defectos (proceso) desde Observaciones
    obs = ops[ops["Detalle"] != ""].copy()
    obs["Categorías"] = obs["Detalle"].map(clasificar_defecto)
    defe = obs.explode("Categorías").dropna(subset=["Categorías"])
    defe = defe[defe["Categorías"] != "Falta de material en kit"]
    defe = defe.rename(columns={"Categorías": "Tipo de defecto"})
    R["defectos"] = defe[["Estación", "Día", "Ciclo", "Operación", "Tipo de ciclo", "Tipo de defecto",
                          "T. operación", "Detalle"]].reset_index(drop=True)
    tab = defe.groupby("Tipo de defecto").size().sort_values(ascending=False).reset_index(name="Frecuencia")
    tab["%"] = 100 * tab["Frecuencia"] / tab["Frecuencia"].sum() if len(tab) else []
    tab["% acumulado"] = tab["%"].cumsum()
    R["pareto_defectos"] = tab

    # --- Defectos de producto (pruebas)
    if not pruebas.empty:
        p = pruebas
        fuera_d = (p["Distancia (cm)"] < LEI_DIST) | (p["Distancia (cm)"] > LES_DIST)
        fuera_l = p["Desviación (cm)"].abs() > LIM_DESV
        R["defectos_producto"] = pd.DataFrame({
            "Defecto de producto": ["Distancia < 195 cm", "Distancia > 205 cm", "Desviación lateral > 5 cm"],
            "Frecuencia": [int((p["Distancia (cm)"] < LEI_DIST).sum()), int((p["Distancia (cm)"] > LES_DIST).sum()),
                           int(fuera_l.sum())]})
        R["regla_cumple_coincide"] = int(((~(fuera_d | fuera_l)) == p["Cumple"]).sum())

    # --- Scrap y retrabajo
    nc = R["produccion"]["No conformes"]
    R["scrap"] = {"piezas": nc, "pct": 100 * nc / probados if probados else np.nan}
    rt = ops[ops["Detalle"].map(norm).str.contains("retrabajo")]
    R["retrabajo"] = {"programados": nc, "ejecutados": 0, "tiempo_programados_s": 0.0,
                      "en_proceso": int(len(rt)), "tiempo_en_proceso_s": float(rt["T. operación"].sum()),
                      "pct_en_proceso": 100 * len(rt) / iniciados if iniciados else np.nan,
                      "detalle": rt[["Estación", "Día", "Ciclo", "Operación", "T. operación", "Detalle"]]}

    # --- Movimientos y transportes
    tr = e4[e4["Categoría"] == "Transporte"] if not e4.empty else pd.DataFrame(columns=["Tiempo (s)"])
    tr123 = ops[ops["T. transporte"] > 0]
    n_tr = len(tr) + len(tr123)
    t_tr = tr["Tiempo (s)"].sum() + tr123["T. transporte"].sum()
    mov = ops[ops["Tipo de ciclo"].map(norm).str.contains("movimiento")]
    R["transportes"] = {"frecuencia": n_tr, "tiempo_s": float(t_tr), "tiempo_medio_s": float(t_tr / n_tr) if n_tr else np.nan,
                        "distancia_m": n_tr * dist_cm / 100, "dist_por_carro_m": 2 * dist_cm / 100,
                        "por_tipo": tr.groupby("Operación")["Tiempo (s)"].agg(["count", "sum", "mean"]).reset_index()
                        if len(tr) else pd.DataFrame()}
    R["movimientos"] = {"frecuencia": int(len(mov)), "tiempo_s": float(mov["T. neto"].sum()),
                        "detalle": mov[["Estación", "Día", "Ciclo", "Operación", "T. neto", "Detalle"]]}

    # --- VA / NVA
    va = trabajo["T. neto"].sum()
    nva_esp = ops["T. espera"].sum()
    nva_ocio4 = e4["T. espera"].sum() if not e4.empty else 0
    nva_tr = t_tr
    nva_ins = ct4["Inspección (s)"].sum() if not ct4.empty else 0
    nva_emp = ct4["Empaque (s)"].sum() if not ct4.empty else 0
    va_tab = pd.DataFrame({
        "Actividad": ["Fabricación y ensamble (E1–E3)", "Esperas en ensamble (E1–E3)",
                      "E4 esperando carros (ociosidad)", "Transportes", "Inspección", "Empaque"],
        "Clasificación": ["VA", "NVA", "NVA", "NVA", "NVA", "NVA"],
        "Tiempo (s)": [va, nva_esp, nva_ocio4, nva_tr, nva_ins, nva_emp]})
    va_tab["%"] = 100 * va_tab["Tiempo (s)"] / va_tab["Tiempo (s)"].sum()
    R["va_nva"] = va_tab
    # por estación
    por_est = []
    for est, g in ops.groupby("Estación"):
        por_est.append({"Estación": est, "VA (s)": g.loc[~g["Es espera"], "T. neto"].sum(),
                        "NVA (s)": g["T. espera"].sum() + g["T. transporte"].sum()})
    if not ct4.empty:
        por_est.append({"Estación": "E4", "VA (s)": 0.0,
                        "NVA (s)": ct4[["Inspección (s)", "Transporte (s)", "Empaque (s)", "Espera (s)"]].sum().sum()})
    pe = pd.DataFrame(por_est)
    pe["% VA"] = 100 * pe["VA (s)"] / (pe["VA (s)"] + pe["NVA (s)"])
    R["va_estacion"] = pe

    # --- Desperdicios por tipo de ciclo
    dsp = ops[~ops["Tipo de ciclo"].map(norm).isin(["normal", ""]) & ~ops["Tipo de ciclo"].map(norm).str.startswith("seguimiento")].copy()
    dsp["Desperdicio"] = dsp["Tipo de ciclo"].str.split("/").map(lambda xs: [x.strip() for x in xs])
    dsp = dsp.explode("Desperdicio")
    dsp["Desperdicio"] = dsp["Desperdicio"].replace({"Interrumpido": "Espera", "Espera entre operaciones": "Espera"})
    dsp["Tiempo (s)"] = np.where(dsp["Es espera"], dsp["T. espera"], dsp["T. operación"])
    R["desperdicios"] = (dsp.groupby(["Desperdicio", "Estación"])
                         .agg(Frecuencia=("Operación", "size"), **{"Tiempo (s)": ("Tiempo (s)", "sum")})
                         .reset_index())

    lt_dia = lt_df.groupby("Día fin E3")["Lead time (s)"].mean()
    R["lead_time_dia"] = lt_dia
    R["ct4"] = ct4
    R["pruebas"] = pruebas
    R["takt"] = takt
    R["dist_cm"] = dist_cm
    return R


# ---------------------------------------------------------------------------
# Hallazgos automáticos (se reescriben solos si cambian los datos)
# ---------------------------------------------------------------------------
def hallazgos(R: dict) -> list[tuple[str, str]]:
    """Lista de (icono, texto HTML)."""
    h = []
    cr = R["ciclo_resumen"].set_index("Estación")
    cb = R["cuello_botella"]
    if cb in cr.index:
        f = cr.loc[cb]
        h.append(("", f"<b>Cuello de botella: {cb}</b>. Su ciclo promedio es <b>{f['Media']:.1f} s</b>, "
                       f"el {f['% del takt']:.0f} % del takt ({R['takt']:.0f} s). "
                       f"{int(f['Carros > takt'])} de {int(f['n'])} carros lo rebasaron."))
    cap = R["capacidad_takt"]
    if R["productividad"] >= cap:
        h.append(("", f"La línea produjo <b>{R['productividad']:.2f} carros/h</b>, por encima de los <b>{cap:.0f} carros/h</b> "
                        f"que exige el takt (+{100 * (R['productividad'] / cap - 1):.0f} %)."))
    else:
        h.append(("", f"La línea produjo <b>{R['productividad']:.2f} carros/h</b>, contra <b>{cap:.0f} carros/h</b> "
                        f"que exige el takt: una brecha del {100 * (1 - R['productividad'] / cap):.0f} %."))
    p = R["produccion"]
    if p["Probadas"]:
        h.append(("", f"<b>{p['Conformes']} de {p['Probadas']}</b> carros cumplen la especificación "
                        f"({100 * p['Conformes'] / p['Probadas']:.1f} %). Hay {p['No conformes']} no conformes, "
                        f"programados a retrabajo."))
    if "defectos_producto" in R:
        dp = R["defectos_producto"].sort_values("Frecuencia", ascending=False).iloc[0]
        import html as _html
        h.append(("", f"El defecto de producto más frecuente es <b>{_html.escape(dp['Defecto de producto'])}</b> "
                        f"({int(dp['Frecuencia'])} carros)."))
    pd_ = R["pareto_defectos"]
    if len(pd_):
        h.append(("", f"En el proceso domina <b>{pd_.iloc[0]['Tipo de defecto']}</b> "
                        f"({int(pd_.iloc[0]['Frecuencia'])} casos, {pd_.iloc[0]['%']:.0f} % del total)."))
    lt = R["lead_time_dia"].dropna()
    if len(lt) >= 2:
        cola = " Ese día el WIP se acumuló frente a E3." if lt.iloc[-1] > lt.iloc[0] else ""
        h.append(("", f"El lead time promedio pasó de <b>{lt.iloc[0] / 60:.1f} min</b> (día {int(lt.index[0])}) "
                        f"a <b>{lt.iloc[-1] / 60:.1f} min</b> (día {int(lt.index[-1])}).{cola}"))
    va = R["va_nva"]
    pva = va.loc[va["Clasificación"] == "VA", "%"].sum()
    ocio = va.loc[va["Actividad"].str.startswith("E4 esperando"), "Tiempo (s)"].sum()
    h.append(("", f"<b>{pva:.1f} %</b> del tiempo registrado agrega valor. La E4 pasó "
                    f"<b>{ocio / 60:.0f} min</b> esperando carros, porque E3 no le surte al ritmo del takt."))
    return h


# ---------------------------------------------------------------------------
# Revisión de consistencia de la base (pestaña «Datos» del dashboard)
# ---------------------------------------------------------------------------
def revisar(d: dict, R: dict) -> list[str]:
    """Devuelve avisos en HTML sobre inconsistencias que conviene corregir en el Sheet."""
    notas = []
    ops, e4, bit = d["ops"], d["e4"], d["bitacora"]
    if len(bit):
        notas.append(f"<b>{len(bit)} celdas</b> tienen números que Google Sheets guardó como <b>fecha</b> "
                     f"(por ejemplo, «24.8» quedó como 24/ago). El dashboard las corrige solo; abajo está la lista "
                     f"para arreglarlas en el Sheet (Formato → Número → Automático).")
    # Seguimientos de WIP con número de ciclo distinto al del WIP que continúan
    for est, g in ops.groupby("Estación"):
        ultimo_wip = None
        for r in g.itertuples():
            tipo = norm(r[ops.columns.get_loc("Tipo de ciclo") + 1])
            det = norm(r[ops.columns.get_loc("Detalle") + 1])
            ciclo = r[ops.columns.get_loc("Ciclo") + 1]
            if "wip" in det or tipo == "inventario":
                ultimo_wip = (ciclo, r[ops.columns.get_loc("Día") + 1])
            if tipo.startswith("seguimiento") and ultimo_wip and ciclo != ultimo_wip[0]:
                notas.append(f"<b>{est}</b>: la fila «Seguimiento» del día {r[ops.columns.get_loc('Día') + 1]} tiene "
                             f"ciclo <b>{int(ciclo)}</b>, pero continúa el WIP del ciclo <b>{int(ultimo_wip[0])}</b> "
                             f"(día {ultimo_wip[1]}). Si ese bloque termina el carro {int(ultimo_wip[0])}, renumera en el "
                             f"Sheet esa fila y las siguientes de {est}: así lo maneja la tabla «Tiempos por Ciclo».")
    # Carros sin la operación final en E3
    e3 = ops[ops["Estación"] == "E3"]
    if len(e3):
        con_hilo = set(e3.loc[e3["Operación"].map(norm) == "hilo", "Ciclo"].dropna().astype(int))
        todos = set(e3["Ciclo"].dropna().astype(int))
        sin = sorted(todos - con_hilo)
        if sin:
            txt = (f"el ciclo <b>{sin[0]}</b> no tiene" if len(sin) == 1
                   else f"los ciclos <b>{', '.join(map(str, sin))}</b> no tienen")
            notas.append(f"En E3, {txt} la operación «Hilo» "
                         f"(carro sin terminar o renglón faltante). E3 registra {len(con_hilo)} carros con Hilo y "
                         f"E4 Pruebas registra {len(R['pruebas'])}.")
    ct4 = R["ct4"]
    if "Día (registro E4)" in ct4:
        dif = int((ct4["Día (registro E4)"] != ct4["Día"]).sum())
        if dif:
            notas.append(f"En <b>{dif} carros</b>, el «Día» de la Estación 4 no coincide con el día en que el carro salió "
                         f"de E3. Para la producción diaria se usa el día de salida de E3.")
    if not e4.empty:
        pes = e4[e4["Operación"].map(norm) == "pesado"].groupby("Código").size().reindex(ct4["Código"], fill_value=0)
        dobles = pes[pes > 1]
        faltan = pes[pes == 0]
        if len(dobles):
            notas.append(f"Estación 4: <b>{', '.join(dobles.index)}</b> tiene(n) más de un «Pesado»; probablemente uno "
                         f"pertenece al carro siguiente.")
        if len(faltan):
            notas.append(f"Estación 4: <b>{', '.join(faltan.index)}</b> no tiene(n) fila «Pesado». Complétala(s) con la hoja "
                         f"de registro si la tienes (no se inventan datos).")
        inc = ct4[(ct4["Núm. transportes"] < 2) | (ct4["Inspección (s)"] < 30)]["Código"].tolist()
        if inc:
            notas.append(f"Estación 4: <b>{', '.join(inc)}</b> tiene(n) el registro incompleto (faltan operaciones).")
        dias = e4.groupby("Código")["Día"].nunique()
        for cod in dias[dias > 1].index:
            dd = sorted(e4.loc[e4["Código"] == cod, "Día"].unique())
            notas.append(f"En «Estacion 4», el carro <b>{cod}</b> tiene renglones con distinto «Día» ({', '.join(map(str, dd))}). "
                         f"Se tomó como un solo carro; revisa la columna «Día» de esos renglones.")
        pr_ = d.get("pruebas", pd.DataFrame())
        if len(pr_):
            extra = sorted(set(e4["Código"]) - set(pr_["Código"]))
            if extra:
                notas.append(f"La hoja «Estacion 4» tiene registros del carro <b>{', '.join(extra)}</b>, que no existe en "
                             f"«E4 Pruebas». Suele ser un bloque partido o con número de ciclo repetido; no se cuenta como "
                             f"carro terminado.")
        sin_e3 = sorted(set(ct4["Carro"].astype(int)) - set(e3["Ciclo"].dropna().astype(int))) if len(e3) else []
        if sin_e3:
            notas.append(f"Carro(s) <b>{', '.join(f'C{c:02d}' for c in sin_e3)}</b> aparecen en la Estación 4 pero no en "
                         f"la Estación 3: falta su registro de ensamble final.")
    nm = R["esperas"][~R["esperas"]["Medida"]]
    if len(nm):
        notas.append(f"<b>{len(nm)} espera(s)</b> se registraron sin duración medida.")
    p = R["pruebas"]
    if not p.empty:
        vac = int(p[["Distancia (cm)", "Desviación (cm)", "Tiempo recorrido (s)"]].isna().sum().sum())
        if vac:
            notas.append(f"E4 Pruebas tiene <b>{vac}</b> celdas vacías.")
    return ["⚠️ " + n for n in notas]


# ---------------------------------------------------------------------------
# Filtro por días (para explorar la semana día por día)
# ---------------------------------------------------------------------------
def filtrar(d: dict, dias) -> dict:
    dias = set(int(x) for x in dias)
    out = dict(d)
    out["ops"] = d["ops"][d["ops"]["Día"].isin(dias)].copy()
    if not d["e4"].empty:
        out["e4"] = d["e4"][d["e4"]["Día"].isin(dias)].copy()
        cods = set(out["e4"]["Código"])
        if not d["pruebas"].empty:
            out["pruebas"] = d["pruebas"][d["pruebas"]["Código"].isin(cods)].copy()
    out["fechas"] = {k: v for k, v in d["fechas"].items() if k in dias}
    return out
