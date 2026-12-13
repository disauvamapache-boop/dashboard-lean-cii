"""INICIO — presentación de la empresa, el cliente, el reto y el índice interactivo."""
from __future__ import annotations

import pandas as pd
import streamlit as st

import navegacion as nav
from paginas import datos_fases as D
from ui import (DRIVE_URL, enlace, AMBAR_MARCA, AQUA, BIEN, CARRO, EMPRESA, EMPRESA_CORTO, FILOSOFIA, LOGO, MAL, MARINO, NARANJA_MARCA, RAIZ,
                SEDE, VINO, b64, boton, chips, e, ficha, imagen, kgrid, kpi, lista, seccion, secciones, tabla)

# =============================================================================
# TEXTOS DE LA EMPRESA (puedes editarlos libremente)
# =============================================================================
QUIENES = "Consultoría en ingeniería industrial especializada en Lean Six Sigma: convertimos datos en procesos estables, capaces y medibles."
MISION = "Transformar procesos productivos en sistemas robustos y medibles, reduciendo variabilidad y desperdicio con DMAIC."
VISION = "Ser la consultora referente en manufactura de precisión e industria 4.0 en México."
VALORES = [("", "Calidad", "Se diseña, no se inspecciona"), ("", "Datos", "Medimos antes de decidir"),
           ("", "Mejora continua", "Siempre hay un siguiente paso"), ("", "Equipo", "Metas y resultados compartidos"),
           ("", "Sustentabilidad", "Cero desperdicio, empaque responsable"), ("", "Integridad", "Transparencia y seguridad")]
SERVICIOS = [("", "Diseño del proceso", "Métodos estandarizados"), ("", "Diseño de línea", "Flujo y balanceo"),
             ("", "Análisis estadístico", "MSA, capacidad y DOE"), ("", "Control de calidad", "Inspección y prevención"),
             ("", "Validación", "Pruebas en rampa"), ("", "Logística y empaque", "Protección sustentable"),
             ("", "Documentación", "Manuales, AMEF, planes"), ("", "Control de variabilidad", "Monitoreo continuo")]
CLIENTE = ("Juguetes Con-Sentidos lanzó el Smart Motion Vehicle: un vehículo de precisión impulsado solo por la energía "
           "potencial de una rampa. Las pruebas iniciales mostraron variabilidad, desviaciones, defectos y exceso de scrap.")
VOC = ("Necesitamos un vehículo capaz de desplazarse de manera consistente y controlada, fabricado mediante un sistema "
       "robusto, eficiente y repetible.")
CTQS = D.CTQS
REGLAS = ["Sin motores ni electrónica", "Solo energía potencial (rampa)", "6 estaciones balanceadas",
          "≥ 5 unidades en la validación", "Empaque sustentable + paletizado"]
VALIDACION = ["Producción en vivo", "Estabilidad y capacidad", "Defensa estadística", "Auditoría técnica", "Validación DMAIC"]
EQUIPO = [("Lizeth Vargas Canales", "Jefa de la línea de producción"), ("Saúl Santoyo García", "Supervisor"),
          ("Jimena E. Frade Caballero", "Mantenimiento · Operadora 3"), ("Valeria Padilla Paniagua", "Operadora 1"),
          ("Diana Ruiz Ruiz", "Operadora 2 · Apoyo RD"), ("María José Hernández Ferrer", "Inspectora de Calidad y Empaque")]
CUATRO_CERO = [("Datos en vivo", "El Google Sheet alimenta el dashboard"), ("Trazabilidad", "Cada carro, de C01 a C40"),
               ("Auditoría", "Evidencia por fase, exportable"), ("Hallazgos automáticos", "Se reescriben con los datos")]


def render():
    logo = f'<img src="data:image/png;base64,{LOGO}" style="height:78px">' if LOGO else ""
    carro = f'<div class="car"><img src="data:image/png;base64,{CARRO}"></div>' if CARRO else ""
    st.markdown(f"""<div class="hero" style="padding:34px 34px">
      <div class="logo">{logo}</div>
      <div class="txt"><div class="eyebrow">Consultoría Lean Six Sigma · Industria 4.0</div>
        <h1 style="font-size:2.4rem">{EMPRESA_CORTO}</h1>
        <p style="font-size:1.15rem;margin-top:4px">«{FILOSOFIA}»</p>
        <div class="chips"><span class="chip">Cliente: Juguetes Con-Sentidos</span>
          <span class="chip">Proyecto: Smart Motion Vehicle</span><span class="chip">Metodología DMAIC</span>
          <span class="chip">{SEDE}</span></div></div>{carro}</div>""", unsafe_allow_html=True)

    # Planteamiento del problema y CTQ: siempre visibles en el índice
    st.markdown(f'<div class="prob"><b>Planteamiento del problema.</b> {e(D.PROBLEMA)}</div>', unsafe_allow_html=True)
    st.markdown('<div class="kgrid" style="grid-template-columns:repeat(5,1fr)">' + "".join(
        kpi(n, f'<span style="font-size:.98rem">{e(v)}</span>', "", "", None,
            [MARINO, NARANJA_MARCA, AQUA, AMBAR_MARCA, VINO][i % 5]) for i, (n, v) in enumerate(CTQS)) + "</div>",
                unsafe_allow_html=True)
    a_, b_, c_ = st.columns([1, 1, 1])
    with a_:
        boton("Ver resultados AM vs DM →", key="ini_res", type="primary", on_click=nav.ir,
              args=("resumen", {"sec_resumen": "Tabla de CTQs"}))
    with b_:
        boton("Recorrer el DMAIC desde Definir →", key="ini_def", on_click=nav.ir, args=("definir",))
    with c_:
        enlace("📁 Carpeta de entregables (Drive)", DRIVE_URL)

    SEC = secciones("inicio", ["Índice del dashboard", "Nuestra empresa", "Cliente y reto"])

    if SEC == "Nuestra empresa":
        a, b = st.columns([1.5, 1])
        with a:
            st.markdown(f'<div class="hall" style="font-size:1.12rem;border-left-color:{MARINO}">{e(QUIENES)}</div>',
                        unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            c1.markdown(ficha("Misión", e(MISION), NARANJA_MARCA), unsafe_allow_html=True)
            c2.markdown(ficha("Visión", e(VISION), AQUA), unsafe_allow_html=True)
            seccion("Valores")
            cols = st.columns(3)
            for i, (_, t, d) in enumerate(VALORES):
                cols[i % 3].markdown(kpi(t, f'<span style="font-size:.95rem;font-weight:500">{e(d)}</span>', "", "", None,
                                         [MARINO, NARANJA_MARCA, AQUA, AMBAR_MARCA, BIEN, VINO][i]), unsafe_allow_html=True)
        with b:
            filo = b64("assets/filosofia.png")
            st.markdown(f'''<div class="ficha" style="--c:{AMBAR_MARCA};text-align:center">
              <div class="ft">Nuestra filosofía</div>
              <div style="font-family:Montserrat;font-weight:700;font-size:1.6rem;color:{VINO};margin:8px 0 12px 0">
                «{FILOSOFIA}»</div>
              {f'<img src="data:image/png;base64,{filo}" style="max-height:360px;max-width:100%;border-radius:10px">' if filo else ''}
            </div>''', unsafe_allow_html=True)
        seccion("Lo que hacemos · 8 pilares")
        kgrid(*[kpi(t, f'<span style="font-size:.95rem;font-weight:500">{e(d)}</span>', "", "", None,
                    MARINO if i % 2 == 0 else NARANJA_MARCA) for i, (_, t, d) in enumerate(SERVICIOS)])
        seccion("Nuestro equipo")
        a, b = st.columns([1, 1.2])
        with a:
            imagen(RAIZ / "assets" / "organigrama.png")
        with b:
            kgrid(*[kpi(r, f'<span style="font-size:1rem">{e(n)}</span>', "", "", None,
                        [MARINO, NARANJA_MARCA, AQUA, AMBAR_MARCA, VINO, BIEN][i]) for i, (n, r) in enumerate(EQUIPO)])
            seccion("Empresa 4.0")
            kgrid(*[kpi(t, f'<span style="font-size:.95rem;font-weight:500">{e(d)}</span>', "", "", None, VINO)
                    for t, d in CUATRO_CERO])

    elif SEC == "Cliente y reto":
        a, b = st.columns([1.3, 1])
        with a:
            st.markdown(ficha("Juguetes Con-Sentidos", e(CLIENTE), MARINO), unsafe_allow_html=True)
        with b:
            st.markdown(ficha("Voz del cliente", f'<i style="font-size:1.05rem">«{e(VOC)}»</i>', NARANJA_MARCA),
                        unsafe_allow_html=True)
        seccion("Retos detectados en las pruebas iniciales")
        st.markdown(chips(["Alta variabilidad en distancia y tiempo", "Desviaciones laterales", "Defectos estructurales",
                           "Estaciones desbalanceadas", "Exceso de scrap", "Fallas de empaque"], "⚠️"), unsafe_allow_html=True)
        a, b = st.columns(2)
        with a:
            seccion("Reglas del reto")
            st.markdown(chips(REGLAS), unsafe_allow_html=True)
        with b:
            seccion("Industrial Validation Day")
            st.markdown(chips(VALIDACION), unsafe_allow_html=True)

    else:
        st.markdown("Da clic en cualquier tarjeta para ir a esa parte del dashboard. El 🔎 buscador está arriba de cada página.")
        colores = [MARINO, MARINO, NARANJA_MARCA, AQUA, AMBAR_MARCA, VINO, BIEN]
        filas = [nav.PAGINAS[1:4], nav.PAGINAS[4:7]]
        for fila in filas:
            cols = st.columns(3)
            for col, (pid, ic, nom, tit, desc) in zip(cols, fila):
                with col:
                    st.markdown(f'<div class="card-idx" style="--c:{colores[nav.IDS.index(pid)]}"><div class="ic">{ic}</div>'
                                f'<h4>{e(tit)}</h4><p>{e(desc)}</p></div>', unsafe_allow_html=True)
                    boton(f"Ir a {nom} →", key=f"idx_{pid}", on_click=nav.ir, args=(pid,))
        seccion("Recorrido DMAIC del proyecto")
        st.markdown('<div class="tl">' + "".join(
            f'<div class="st {c}"><div class="dot"></div><b>{f}</b>{e(t)}</div>' for f, t, c in [
                ("Definir", "Charter, QFD, SIPOC, VSM, A3", "hok"), ("Medir", "Gage R&R, línea base, capacidad", "hok"),
                ("Analizar", "Causas raíz y X vitales", "hok"), ("Mejorar", "DOE, balanceo y semana con mejoras", "hok"),
                ("Controlar", "Plan de control y auditoría", "hok"), ("Industrial Validation Day", "Defensa final", "hnow")])
            + "</div>", unsafe_allow_html=True)
        st.markdown(chips(["Escribe en el buscador: takt, scrap, Gage, Pareto, DOE, AMEF, VSM, CTQ, costos, auditoría…"], "🔎"),
                    unsafe_allow_html=True)
        seccion("Respaldo documental")
        a1, b1 = st.columns([1, 2])
        with a1:
            enlace("📁 Abrir carpeta de entregables en Drive", DRIVE_URL, type="primary")
        with b1:
            st.markdown(chips(["Definición", "Medición", "Análisis", "Mejora", "Control", "Comparación"]), unsafe_allow_html=True)

    itm, tec = b64("assets/itm.png"), b64("assets/tecnm.png")
    if itm or tec:
        st.markdown('<div style="display:flex;gap:18px;align-items:center;justify-content:center;margin-top:26px;opacity:.85">'
                    + (f'<img src="data:image/png;base64,{tec}" style="height:46px">' if tec else "")
                    + (f'<img src="data:image/png;base64,{itm}" style="height:52px">' if itm else "")
                    + '<span style="font-size:.8rem;color:#5f6470">Proyecto académico · Ingeniería Industrial<br>'
                      'Instituto Tecnológico de Morelia — TecNM</span></div>', unsafe_allow_html=True)
