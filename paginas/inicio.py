"""INICIO — presentación de la empresa, el cliente, el reto y el índice interactivo."""
from __future__ import annotations

import pandas as pd
import streamlit as st

import navegacion as nav
from ui import (AMBAR_MARCA, AQUA, BIEN, CARRO, EMPRESA, EMPRESA_CORTO, FILOSOFIA, LOGO, MAL, MARINO, NARANJA_MARCA, RAIZ,
                SEDE, VINO, b64, boton, chips, e, ficha, imagen, lista, seccion, secciones, tabla)

# =============================================================================
# TEXTOS DE LA EMPRESA (puedes editarlos libremente)
# =============================================================================
QUIENES = (f"{EMPRESA_CORTO} es una firma de consultoría en ingeniería industrial especializada en Lean Six Sigma. "
           "Diseñamos, medimos, analizamos, mejoramos y controlamos sistemas de manufactura para que cada producto "
           "cumpla, de forma repetible, lo que el cliente espera. Trabajamos con datos: cada decisión de nuestra línea "
           "está respaldada por mediciones, estadística y evidencia verificable en tiempo real.")
MISION = ("Transformar los procesos productivos de nuestros clientes en sistemas robustos, estables y medibles, aplicando "
          "Lean Six Sigma y la metodología DMAIC para reducir la variabilidad, eliminar desperdicios y entregar productos "
          "que cumplan con cada especificación crítica de calidad.")
VISION = ("Ser la consultora de referencia en manufactura de precisión e industria 4.0 en México, reconocida por convertir "
          "datos en decisiones y por entregar procesos capaces, trazables y sustentables.")
VALORES = [
    ("", "Calidad", "Cada unidad debe cumplir sus CTQ's; la calidad se diseña, no se inspecciona."),
    ("", "Decisiones con datos", "Medimos antes de opinar: estadística, capacidad y evidencia en cada decisión."),
    ("", "Mejora continua", "Buscamos siempre la siguiente mejora: Kaizen, estandarización y control."),
    ("", "Trabajo en equipo", "Operadores, supervisión y dirección comparten metas, información y resultados."),
    ("", "Sustentabilidad", "Procesos sin desperdicio y empaques responsables con el medio ambiente."),
    ("", "Integridad y seguridad", "Transparencia total con el cliente y cuidado de las personas en la línea."),
]
SERVICIOS = [
    ("", "Diseño del proceso", "Métodos estandarizados de transformación y ensamble."),
    ("", "Diseño de línea", "Distribución, flujo de materiales y balanceo de cargas."),
    ("", "Análisis estadístico", "MSA (Gage R&R), capacidad de proceso y diseño de experimentos."),
    ("", "Control de calidad", "Inspección en proceso, criterios de aceptación y prevención de defectos."),
    ("", "Validación operacional", "Pruebas funcionales en rampa y pista estandarizada."),
    ("", "Logística y empaque", "Protección del producto, sostenibilidad y almacenamiento."),
    ("", "Documentación industrial", "Manuales, hojas de instrucción, AMEF y planes de control."),
    ("", "Control de variabilidad", "Monitoreo continuo de repetibilidad y reproducibilidad."),
]
CLIENTE = ("Juguetes Con-Sentidos, empresa de juguetes didácticos en plena expansión nacional e internacional, lanzó el "
           "proyecto piloto Smart Motion Vehicle: un vehículo de precisión impulsado solo por la energía potencial de una "
           "rampa estandarizada, sin motores ni electrónica. Las pruebas iniciales mostraron alta variabilidad en distancia "
           "y tiempo, desviaciones laterales, defectos de ensamble, estaciones desbalanceadas y exceso de scrap.")
VOC = ("Necesitamos un vehículo capaz de desplazarse de manera consistente y controlada bajo condiciones operacionales "
       "estandarizadas, fabricado mediante un sistema robusto, eficiente y repetible que garantice calidad, productividad "
       "y estabilidad en cada unidad producida.")
CTQS = [["Distancia recorrida", "200 cm ± 5 cm, sin topes ni daños"], ["Desviación lateral", "Máximo 5 cm respecto a la vertical"],
        ["Tiempo de recorrido", "Estandarizado y estadísticamente estable"], ["Scrap", "< 5 % de la producción"],
        ["Productividad", "≥ 5 piezas por hora"], ["Estaciones de trabajo", "6 (incluye inspección y empaque)"],
        ["Capacidad del proceso", "Cp y Cpk ≥ 1.33"], ["Seguridad estructural", "Cero desprendimientos"],
        ["Empaque", "Resistente, funcional y sustentable"]]
EQUIPO = [("Lizeth Vargas Canales", "Representante de la Dirección"), ("Saúl Santoyo García", "Supervisor"),
          ("Jimena E. Frade Caballero", "Encargada de mantenimiento / Operadora 3"),
          ("Diana Ruiz Ruiz", "Operadora 1"), ("Valeria Padilla Paniagua", "Operadora 2"),
          ("María José Hernández Ferrer", "Inspectora de Calidad y Empaque de Producto Terminado")]
CUATRO_CERO = [("", "Datos en vivo", "La semana de producción se lee directo del Google Sheet: al editarlo, todo se recalcula."),
               ("", "Trazabilidad", "Cada carro (C01…C40) se puede seguir por estación, tiempo, defecto y prueba de calidad."),
               ("", "Listo para auditoría", "Evidencia por fase, bitácora de correcciones de datos y reporte exportable."),
               ("", "Hallazgos automáticos", "Los textos de diagnóstico se reescriben solos cuando cambian los datos.")]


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

    SEC = secciones("inicio", ["Nuestra empresa", "Cliente y reto", "Índice del dashboard"])

    if SEC == "Nuestra empresa":
        a, b = st.columns([1.5, 1])
        with a:
            st.markdown(ficha("¿Quiénes somos?", e(QUIENES), MARINO, ""), unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            c1.markdown(ficha("Misión", e(MISION), NARANJA_MARCA, ""), unsafe_allow_html=True)
            c2.markdown(ficha("Visión", e(VISION), AQUA, ""), unsafe_allow_html=True)
        with b:
            filo = b64("assets/filosofia.png")
            st.markdown(f'''<div class="ficha" style="--c:{AMBAR_MARCA};text-align:center">
              <div class="ft">Nuestra filosofía</div>
              <div style="font-family:Montserrat;font-weight:800;font-size:1.6rem;color:{VINO};margin:8px 0 12px 0">
                «{FILOSOFIA}»</div>
              {f'<img src="data:image/png;base64,{filo}" style="max-height:330px;max-width:100%;border-radius:10px">' if filo else ''}
            </div>''', unsafe_allow_html=True)
        seccion("Nuestros valores")
        cols = st.columns(3)
        for i, (ic, t, d) in enumerate(VALORES):
            cols[i % 3].markdown(ficha(t, e(d), [MARINO, NARANJA_MARCA, AQUA, AMBAR_MARCA, BIEN, VINO][i], ic),
                                 unsafe_allow_html=True)
        seccion("Lo que hacemos · 8 pilares operativos")
        cols = st.columns(4)
        for i, (ic, t, d) in enumerate(SERVICIOS):
            cols[i % 4].markdown(ficha(t, e(d), MARINO if i % 2 == 0 else NARANJA_MARCA, ic), unsafe_allow_html=True)
        seccion("Nuestro equipo")
        a, b = st.columns([1, 1.2])
        with a:
            imagen(RAIZ / "assets" / "organigrama.png")
        with b:
            for n, r in EQUIPO:
                st.markdown(f'<div class="hall"><b>{e(n)}</b> — {e(r)}</div>', unsafe_allow_html=True)
            seccion("Somos una empresa 4.0")
            for ic, t, d in CUATRO_CERO:
                st.markdown(f'<div class="hall">{ic} <b>{e(t)}:</b> {e(d)}</div>', unsafe_allow_html=True)

    elif SEC == "Cliente y reto":
        a, b = st.columns([1.3, 1])
        with a:
            st.markdown(ficha("Nuestro cliente: Juguetes Con-Sentidos", e(CLIENTE), MARINO, ""), unsafe_allow_html=True)
            st.markdown(ficha("Voz del cliente (VOC)", f"<i>«{e(VOC)}»</i>", NARANJA_MARCA, ""), unsafe_allow_html=True)
            st.markdown(ficha("Reglas del reto", lista([
                "Sin motores eléctricos, sistemas electrónicos ni automatización externa.",
                "El vehículo se mueve solo por energía potencial al liberarse en una rampa estandarizada.",
                "Línea obligatoria de 6 estaciones, balanceada (tiempos de ciclo, flujo, ergonomía y mudas).",
                "Corrida de validación: mínimo 5 unidades funcionales con estabilidad estadística demostrada.",
                "Empaque individual sustentable y propuesta de paletizado para distribución internacional."]), VINO, ""),
                unsafe_allow_html=True)
        with b:
            seccion("CTQ's del cliente")
            tabla(pd.DataFrame(CTQS, columns=["CTQ", "Especificación"]))
            st.markdown(ficha("Evento final: Industrial Validation Day", lista([
                "Producir en vivo bajo condiciones reales.", "Demostrar estabilidad y capacidad de la línea.",
                "Defender resultados estadísticos con evidencia.", "Soportar auditorías técnicas de proceso y documentación.",
                "Validar la efectividad de las mejoras DMAIC."]), AMBAR_MARCA, ""), unsafe_allow_html=True)

    else:
        st.markdown("Da clic en cualquier tarjeta para ir a esa parte del dashboard. También puedes usar el "
                    "**buscador** de la barra lateral desde cualquier página.")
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
                ("Analizar", "Causas raíz y X vitales", "hok"), ("Mejorar", "Pre y post producción", "hok"),
                ("Controlar", "Plan de control y auditoría", "hnow"), ("Industrial Validation Day", "Defensa final", "")])
            + "</div>", unsafe_allow_html=True)
        st.markdown(chips(["Escribe en el buscador: takt, scrap, Gage, Pareto, kanban, VSM, CTQ, E3, lead time…"], ""),
                    unsafe_allow_html=True)

    itm, tec = b64("assets/itm.png"), b64("assets/tecnm.png")
    if itm or tec:
        st.markdown('<div style="display:flex;gap:18px;align-items:center;justify-content:center;margin-top:26px;opacity:.85">'
                    + (f'<img src="data:image/png;base64,{tec}" style="height:46px">' if tec else "")
                    + (f'<img src="data:image/png;base64,{itm}" style="height:52px">' if itm else "")
                    + '<span style="font-size:.8rem;color:#5f6470">Proyecto académico · Ingeniería Industrial<br>'
                      'Instituto Tecnológico de Morelia — TecNM</span></div>', unsafe_allow_html=True)
