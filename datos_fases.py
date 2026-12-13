"""Cifras de los entregables (carpeta DATOS DASHBOARD). AM = antes de la mejora (semana 2) · DM = después (semana 3).

Cada bloque indica el archivo de origen. Si un entregable cambia, se actualiza aquí y todo el dashboard se ajusta.
"""

# ----------------------------------------------------------------------------- PROBLEMA Y CTQ (index/CTQ´s.docx)
PROBLEMA = ("El Smart Motion Vehicle no cumple las especificaciones del cliente: alta variabilidad en la distancia, "
            "desviaciones laterales, defectos estructurales, estaciones desbalanceadas y exceso de scrap "
            "(94.44 % en la semana 2: 17 de 18 carritos).")
CTQS = [  # (CTQ, especificación, ícono corto)
    ("Distancia recorrida", "200 ± 5 cm"), ("Desviación lateral", "≤ 5 cm"), ("Tiempo de recorrido", "Estable"),
    ("Scrap", "< 5 %"), ("Productividad", "≥ 5 pz/h"), ("Estaciones", "6"), ("Capacidad", "Cp, Cpk ≥ 1.33"),
    ("Variabilidad", "Mínima, bajo control"), ("Seguridad estructural", "0 desprendimientos"),
    ("Empaque", "Resistente y sustentable")]

# ----------------------------------------------------------------------------- MEDIR · Gage R&R (2.3 / 4.0 / 2.2)
GAGE = [  # instrumento, %VE, %Tol (None = no aplica), ndc, p operadores, veredicto
    ("Báscula (peso)", 8.09, 6.45, "17", "p = 0.631", "Aceptable"),
    ("Flexómetro (distancia)", 0.35, 3.29, "397", "p = 0.003", "Aceptable"),
    ("Video (tiempos de ciclo)", 0.00, None, "—", "Sin variación", "Aceptable ≥ 20 s"),
    ("Cronómetro (tiempo de recorrido)", 0.34, None, "—", "p = 0.126", "Aceptable"),
]
FLEX_PRIMER_ESTUDIO = 31.16  # P/T del primer estudio del flexómetro (acción correctiva: operador reemplazado)

# ----------------------------------------------------------------------------- MEDIR · Línea base del tiempo de ciclo
# (2.4 Línea Base AM · 2.4 Resultados AM · 4.5 Resultados DM · 6.2 Línea Base AM vs DM)
LEI_TC, LES_TC, NOM_TC = 240.0, 720.0, 480.0
TC = {
    "AM": dict(n=14, media=709.93, mediana=718.0, s_cp=87.36, s_lp=77.73, cp=0.92, cpk=0.04, pp=1.03, ppk=0.04,
               z_cp=0.12, z_lp=0.13, ppm_lp=448453.41, ppm_cp=454107.38, yield_=55.15, ad_p=0.354,
               lci=447.82, lcs=972.04, mr=98.54, fuera_les="5 de 14"),
    "DM": dict(n=40, media=478.80, mediana=None, s_cp=62.52, s_lp=67.19, cp=1.28, cpk=1.27, pp=1.19, ppk=1.18,
               z_cp=3.66, z_lp=3.39, ppm_lp=355.40, ppm_cp=123.94, yield_=99.96, ad_p=0.182,
               lci=291.30, lcs=666.40, mr=70.5, fuera_les="0 de 40"),
}

# ----------------------------------------------------------------------------- CTQ funcionales (2.4 CTQs AM · 4.5 CTQs DM)
CTQ_CAP = {  # var: (AM dict, DM dict)
    "Distancia": dict(unidad="cm", lei=195, les=205,
                      AM=dict(n=17, media=188.98, mediana=232.3, s=96.74, ind=-0.57, idx="Cnpk", ppm=941176, cumple=5.88,
                              dist="No normal (percentiles)"),
                      DM=dict(n=40, media=198.39, mediana=197.55, s=5.631, ind=0.20, idx="Ppk", cpk=0.22, ppm=393875.07,
                              cumple=70.0, dist="Normal (p = 0.251)")),
    "Desviación lateral": dict(unidad="cm", lei=None, les=5,
                               AM=dict(n=17, media=17.95, mediana=8.5, s=22.18, ind=-0.05, idx="Cnpk", ppm=705882,
                                       cumple=29.41, dist="No normal (percentiles)"),
                               DM=dict(n=40, media=2.85, mediana=2.30, s=3.059, ind=0.31, idx="Ppk", ppm=176552.66,
                                       cumple=82.5, dist="Weibull 3P (p = 0.265)")),
    "Tiempo de recorrido": dict(unidad="s", lei=2.01, les=4.33,
                                AM=dict(n=17, media=3.82, mediana=4.0, s=1.07, ind=0.33, idx="Cnpk", ppm=470588,
                                        cumple=52.94, dist="No normal (percentiles)"),
                                DM=dict(n=40, media=3.167, mediana=3.20, s=0.386, ind=1.00, idx="Ppk", cpk=1.10, ppm=2653.65,
                                        cumple=100.0, dist="Normal (p = 0.527)")),
}
# Corridas de la semana 2 (2.1 Base de Datos Semana AM · Estación 6 · Rampa): día, ciclo, distancia, desviación
CORRIDAS_AM = [(1, 1, 4.2, 1.3), (1, 2, 204.1, 9.1), (1, 3, 10, 5.1), (2, 1, 0, 0), (2, 2, 232.3, 0.5), (2, 3, 275, 85),
               (3, 1, 219, 49.5), (3, 2, 169, 27), (3, 3, 280.4, 28), (3, 4, 142.9, 24.9), (4, 1, 253.7, 29.8),
               (4, 2, 250.2, 7), (4, 3, 191.7, 10.3), (4, 4, 244, 12), (4, 5, 250, 28.5), (5, 1, 253.2, 8.5),
               (5, 2, 258.1, 3), (5, 3, 117.7, 5.5)]

# ----------------------------------------------------------------------------- MÉTRICAS LEAN / VSM
VSM_AM = dict(takt=540, jornada_min=45, est=["E1", "E2", "E3", "E4", "E5", "E6"],
              tc=[245.58, 267.0, 256.65, 268.0, 691.86, 285.7], tf=[89.65, 86.48, 96.41, 96.41, 100, 86.0],
              scrap=[0, 2.0, 2.17, 0, 0, 94.44], lead_dias=9.73, tva=3060.94, pce=11.6, buenos_dia=0.2,
              semanal=17, ritmo=794.12, lt25_sem=26.9, inv_dias=[4, 0.4, 0.4, 0.4, 0.4, 2.6, 1])
VSM_DM = dict(takt=720, jornada_min=60, est=["E1", "E2", "E3", "E4"], tc=[384.08, 402.31, 481.69, 77.03],
              tf=[99.98, 93.2, 98.3, 25.3], defectos=[20, 40, 10.3, 40], lead_dias=3.63, tva=1210.49, pce=9.3,
              tnva=11872.20, ritmo=450, lt25_sem=1.8, lt25_dias=8.8, efic_ciclo=90.0)
VSM_FUT = dict(c=452, est=["E1", "E2", "E3"], tc=[451.38, 446.06, 434.58], efic_antes=69.8, efic=98.2,
               tareas=["Parte 7 · Parte 3 · Parte 1", "Parte 6 · Ens. A · Parte 4 · Parte 5 · Ens. 2",
                       "Parte 2 · Ens. 1 · Ens. B · Hilo · Inspección y empaque"])
BALANCEO_SEM3 = [  # 4.4 Balanceo (takt 360 s): elemento, estación, tiempo
    ("Parte 4", "E1", 40.34), ("Parte 7", "E1", 272.45), ("Parte 5", "E1", 25.49), ("Parte 6", "E2", 137.88),
    ("Parte 1", "E2", 43.13), ("Parte 2", "E2", 43.13), ("Ensamble 2", "E2", 62.57), ("Ensamble A", "E2", 54.12),
    ("Parte 3", "E3", 143.19), ("Ensamble 1", "E3", 97.58), ("Ensamble B", "E3", 39.44), ("Ensamble C", "E3", 49.94),
    ("Hilo", "E3", 13.4), ("Inspección y empaque", "E4", 77.03)]  # E4: TC del VSM actual (semana 3)
BALANCEO_PROP = [  # 4.9 Nuevo balanceo (C = 452 s)
    ("Parte 7", "E1", 252.25), ("Parte 3", "E1", 161.1), ("Parte 1", "E1", 38.03), ("Parte 6", "E2", 168.14),
    ("Ensamble A", "E2", 75.05), ("Parte 4", "E2", 62.12), ("Parte 5", "E2", 61.31), ("Ensamble 2", "E2", 79.44),
    ("Parte 2", "E3", 41.08), ("Ensamble 1", "E3", 107.82), ("Ensamble B", "E3", 114.01), ("Hilo", "E3", 94.64),
    ("Inspección y empaque", "E3", 77.03)]
LAYOUT = dict(am=4.5291, dm=3.1788)

# ----------------------------------------------------------------------------- DESPERDICIOS AM (3.8)
DESPERDICIOS_AM = [("Retrabajo de tensado / enredo de hilo", 14, "eventos"), ("Ensamble 4 flojo o retrabajado", 12, "carritos"),
                   ("Hilo roto en rampa", 5, "hilos"), ("Carritos incompletos", 4, "carritos"), ("Pieza defectuosa (Parte 6)", 1, "pieza")]

# ----------------------------------------------------------------------------- PARETO DE FALLAS (6.3)
PARETO_AM = [("Tensado de hilo", 13), ("Ensamble 4", 10), ("Acomodo de cuna", 2), ("Ensamble 2", 2), ("Ensamble 3", 2),
             ("Colocación de hilo", 1), ("Otro", 1)]
PARETO_DM = [("Ajuste forzado poka-yoke (torque)", 10), ("Caída / deslizamiento de componentes", 8),
             ("Pieza mal colocada", 5), ("Tornillo corto", 5), ("Pieza incorrecta", 4), ("Tuerca defectuosa", 3),
             ("Tuerca barrida", 3), ("Retrabajo en proceso", 2), ("Orificio equivocado", 2), ("Atasco de tuerca", 1),
             ("Tuerca mal sujetada", 1)]
DEFECTOS_UNIDAD = dict(AM=(31, 17, 1.824), DM=(44, 40, 1.100))

# ----------------------------------------------------------------------------- COSTOS (6.4)
COSTOS = dict(
    AM=dict(mp=23140.80, mo=11167.50, gif=593.81, total=34902.11, unitario=1939.01, conformes=1, scrap=17,
            costo_scrap=32963.10, absorbido=34902.11, precio=45372.74),
    DM=dict(mp=24580.92, mo=11167.50, gif=689.99, total=36438.41, unitario=910.96, conformes=25, scrap=15,
            costo_scrap=13664.40, absorbido=1457.54, precio=1894.80))

# ----------------------------------------------------------------------------- EMPAQUE (4.7)
EMPAQUE = [("Cartón microcorrugado", 129.95, "Reciclable"), ("Caja interna PVC", 7.61, "Plástico"),
           ("Ventana de acetato", 3.76, "Plástico"), ("Adhesivos / auxiliares", 2.50, "Otro")]

# ----------------------------------------------------------------------------- ANALIZAR
# Lluvia de ideas (3.2): CTQ, variable, tipo
LLUVIA = [
    ("Distancia", "Número de vueltas del hilo", "Proceso"), ("Distancia", "Longitud del hilo", "Material"),
    ("Distancia", "Grosor del hilo", "Material"), ("Distancia", "Dimensión de la cinta", "Material"),
    ("Distancia", "Sujeción del hilo al eje", "Proceso"), ("Distancia", "Inclinación de la rampa", "Herramienta"),
    ("Distancia", "Limpieza de la pista", "Ambiental"), ("Distancia", "Punto de referencia y láser", "Medición"),
    ("Desviación", "Masa del carrito", "Material"), ("Desviación", "Holgura de ejes", "Material"),
    ("Desviación", "Tuercas del chasis", "Material"), ("Desviación", "Colocación de ruedas", "Humana"),
    ("Desviación", "Balanceo de neumáticos", "Material"), ("Desviación", "Liberación del carrito", "Humana"),
    ("Desviación", "Uso de la escuadra", "Medición"), ("Tiempo", "Posición inicial en rampa", "Humana"),
    ("Tiempo", "Fricción ruedas-ejes", "Herramienta"), ("Tiempo", "Desalineación de ejes", "Herramienta"),
    ("Tiempo", "Irregularidades de la pista", "Ambiental"), ("Tiempo", "Peso total", "Material"),
    ("Tiempo", "Cronometraje en video", "Medición"), ("Seguridad", "Torque de apriete", "Proceso"),
    ("Seguridad", "Secuencia de apriete", "Proceso"), ("Seguridad", "Compatibilidad de herramientas", "Herramienta"),
    ("Seguridad", "Piezas deformadas", "Material"), ("Seguridad", "Método de inspección", "Inspección"),
    ("Scrap", "Detección tardía de defectos", "Inspección"), ("Scrap", "Fatiga del operador", "Humana"),
    ("Productividad", "Carga de la estación 5", "Proceso"), ("Productividad", "Flujo push sin límite de WIP", "Proceso"),
    ("Productividad", "Reabastecimiento", "Material"), ("Productividad", "Iluminación y ruido", "Ambiental"),
    ("Capacidad", "Método de prueba no estándar", "Proceso")]
# DCA de X potenciales (3.3): X, p(Y1), p(Y2), p(Y3), vital Y1, Y2, Y3
DCA_X = [("X1 · Número de vueltas", 0.005, 0.307, 0.000, 1, 0, 1), ("X2 · Grosor del hilo", 0.000, 0.213, 0.001, 1, 0, 1),
         ("X3 · Dimensión de cinta", 0.780, 0.39, 0.000, 0, 0, 1), ("X4 · Longitud del hilo", 0.000, 0.060, 0.000, 1, 0, 1),
         ("X5 · Masa del carrito", 0.150, 0.005, 0.078, 0, 1, 0), ("X6 · Holgura de ejes", 0.943, 0.024, 0.000, 0, 1, 1),
         ("X7 · Tuercas del chasis (popote)", 0.469, 0.018, 0.000, 0, 1, 1),
         ("X8 · Sujeción del hilo", 0.000, 0.000, 0.026, 1, 1, 1)]
# Correlación de configuraciones X vs Y (3.10, Python): factor -> (niveles, [Y1], [Y2], [Y3])
CORR = {
    "Vueltas del hilo": (["T1", "T2", "T3", "T4"], [0.439, -0.327, 0.162, -0.274], [-0.124, 0.302, -0.130, -0.048],
                         [0.464, -0.167, 0.295, -0.592]),
    "Grosor del hilo": (["Delgado", "Grueso"], [0.546, -0.546], [0.201, -0.201], [0.500, -0.500]),
    "Dimensión de cinta": (["12 mm", "6 mm"], [0.046, -0.046], [-0.101, 0.101], [-0.546, 0.546]),
    "Longitud del hilo": (["256", "318", "365", "417"], [-0.790, -0.186, 0.321, 0.655], [-0.492, 0.198, 0.359, -0.064],
                          [-0.419, -0.325, -0.037, 0.782]),
    "Masa": (["187 g", "268.5 g", "350 g"], [-0.145, -0.149, 0.294], [0.514, -0.298, -0.216], [-0.230, -0.016, 0.246]),
    "Holgura": (["10", "2.4", "Sin"], [-0.022, -0.032, 0.055], [0.142, -0.191, 0.049], [-0.235, -0.427, 0.662]),
    "Popote": (["Con", "Sin"], [-0.118, 0.118], [-0.372, 0.372], [-0.650, 0.650]),
    "Tipo de sujeción": (["Industrial", "Masking", "Nudo"], [-0.485, 0.544, -0.059], [-0.167, 0.659, -0.492],
                         [-0.378, 0.334, 0.044]),
}
# Medias por nivel (3.10): factor -> (niveles numéricos/etiquetas, Y1, Y2, Y3)
MEDIAS = {
    "Longitud del hilo (mm)": ([256, 318, 365, 417], [111.54, 201.41, 276.80, 326.49], [4.07, 14.47, 16.90, 10.53],
                               [3.16, 3.38, 4.08, 6.04]),
    "Masa (g)": ([187, 268.5, 350], [289.58, 289.10, 340.69], [37.64, 16.55, 18.66], [4.04, 4.30, 4.63]),
}
PCA_VAR = [51.2, 31.2, 17.5]
PCA_CARGAS = {"Y1 Distancia": [0.682, -0.100, 0.725], "Y2 Desviación": [0.375, 0.898, -0.229],
              "Y3 Tiempo": [0.628, -0.428, -0.650]}

# AMEF (3.5 proceso, 3.5 producto, 4.0 diseño): paso, NPR inicial, NPR final
AMEF_PROCESO = [("Kitting", 294, 56), ("E1 · Parte 4", 336, 30), ("E1 · Parte 7 (holgura)", 392, 64),
                ("E2 · Parte 6", 336, 80), ("E2 · Subensamble 2", 280, 80), ("E2 · Subensamble A", 336, 80),
                ("E3 · Parte 3 / Ens. 1", 280, 80), ("E3 · Ensamble B", 448, 64), ("E3 · Ensamble C", 280, 80)]
AMEF_DISENO = [("Hilo · longitud libre", 448, 128), ("Ejes · sujeción del hilo", 512, 128),
               ("Ejes · posición del hilo", 392, 112), ("Ejes · enrollado", 448, 128), ("Rodetes (riesgo nuevo)", 320, 96)]

# ----------------------------------------------------------------------------- MEJORAR · DOE 2^(5-1) (4.2)
DOE_F = {  # respuesta -> [(término, F, p)]
    "Y1 · Distancia": [("Grosor", 3741.52, 0.010), ("Longitud", 2282.23, 0.013), ("Popote", 940.48, 0.021),
                       ("Holgura", 347.99, 0.034), ("Cinta", 180.40, 0.047), ("Grosor×Longitud", 1690.25, 0.015),
                       ("Longitud×Holgura", 900.17, 0.021), ("Cinta×Popote", 491.98, 0.029), ("Cinta×Holgura", 331.39, 0.035),
                       ("Holgura×Popote", 323.24, 0.035)],
    "Y2 · Desviación": [("Cinta", 442.96, 0.000), ("Longitud", 269.97, 0.000), ("Grosor", 174.30, 0.000),
                        ("Holgura", 32.16, 0.005), ("Popote", 9.62, 0.036), ("Longitud×Holgura", 520.00, 0.000),
                        ("Longitud×Popote", 254.57, 0.000), ("Cinta×Holgura", 177.07, 0.000), ("Grosor×Longitud", 33.53, 0.004),
                        ("Grosor×Holgura", 11.37, 0.028), ("Grosor×Popote", 10.97, 0.030)],
    "Y3 · Tiempo": [("Grosor", 3624.26, 0.000), ("Cinta", 1058.50, 0.000), ("Longitud", 42.18, 0.007),
                    ("Holgura", 15.47, 0.029), ("Popote", 13.63, 0.034), ("Cinta×Longitud", 1393.28, 0.000),
                    ("Grosor×Cinta", 1246.61, 0.000), ("Holgura×Popote", 1092.10, 0.000), ("Grosor×Popote", 343.00, 0.000),
                    ("Longitud×Holgura", 294.60, 0.000), ("Grosor×Holgura", 83.67, 0.003), ("Longitud×Popote", 67.45, 0.004)],
}
OPTIMO = [("Grosor del hilo", "Delgado"), ("Dimensión de cinta", "12 mm"), ("Longitud del hilo", "333.5 mm"),
          ("Holgura", "Sin holgura"), ("Popote", "Con popote")]
DESEAB = [("Compuesta", 0.5197), ("Y1 Distancia", 1.0), ("Y2 Desviación", 0.418), ("Y3 Tiempo", 0.336)]
# DCA de validación (4.0): nivel, n, media, desv
DCA_PISTA = [("Con papel", 20, 186.400, 2.004), ("Sin papel", 20, 200.095, 1.494)]
DCA_HILO = [("Tipo 1", 14, 200.300, 1.595), ("Tipo 2", 13, 189.600, 1.904), ("Tipo 3", 13, 211.200, 1.793)]

# ----------------------------------------------------------------------------- CONTROLAR (5.1 – 5.4)
PLAN_CONTROL = [  # paso, variable, unidad, gráfico, frecuencia, reacción
    ("Montaje del frenado", "Distancia de hilo", "cm", "X-R", "Cada instalación", "Reproceso"),
    ("Inspección del carrito", "Productos defectuosos", "Pasa / no pasa", "P", "Al final de la producción", "Scrap"),
    ("Prueba de rampa", "Distancia recorrida", "cm", "X-R", "Cada carrito", "Scrap"),
    ("Prueba de rampa", "Desviación lateral", "cm", "X-R", "Cada carrito", "Scrap"),
    ("Prueba de rampa", "Tiempo de recorrido", "s", "X-R", "Cada carrito", "Reproceso"),
    ("Inspección del empaque", "Funcionalidad del empaque", "Pasa / no pasa", "NP", "Cada carrito", "Reproceso")]
RIESGOS = [("Hilo enredado", 16, 8), ("Tensión de hilo", 900, 54), ("Colocación en rampa", 630, 36),
           ("Distancia y desviación", 900, 54), ("Tiempo de empaque", 12, 6)]
AUDITORIA = dict(ad=23, na=2, nc=3, nivel="Intermedio", fecha="03/dic/2026", lider="Angélica Ontiveros García",
                 norma="ISO 9001:2015 · NMX-CC-9001-IMNC-2015 · NOM-015-SCFI-2007")
NO_CONF = [("7.1.5", "Recursos de seguimiento y medición", "Sin evidencia vigente de verificación o calibración de instrumentos."),
           ("7.5.3", "Control de la información documentada", "Instructivos y ayudas visuales sin código, revisión ni vigencia."),
           ("8.7", "Control de salidas no conformes", "Unidades defectuosas sin etiqueta, segregación ni registro de disposición.")]
AGENDA_AUDIT = [("Apertura", "08:30", "08:40"), ("Recorrido", "08:40", "08:50"), ("Dirección estratégica", "08:50", "09:30"),
                ("Ensamble: MP y estaciones", "08:50", "09:30"), ("Pruebas de calidad y empaque", "08:50", "09:30"),
                ("Revisión por la dirección", "09:30", "10:00"), ("Revisión de hallazgos", "10:00", "10:20"),
                ("Cierre", "10:20", "10:30")]
CALIBRACION = [("Báscula TRUPER", "Masas F2 (5 y 10 g)", "Anual (EMA)", "Antes de cada lote", "± 0.02 g"),
               ("Flexómetro STANLEY", "Cinta patrón certificada", "Anual (EMA)", "50 · 100 · 200 cm", "± 0.7 mm a 2 m"),
               ("Video (Larix)", "Cronómetro calibrado", "Se verifica", "5 eventos CRODE", "≤ 1 s (≥ 20 s)"),
               ("Simulador CRODE", "Cronómetro calibrado", "Semestral", "10 repeticiones", "6.0 ± 0.1 s")]

# ----------------------------------------------------------------------------- GRÁFICAS DE CONTROL
# Tiempo de ciclo por carro de la semana 2 = Estación 5 (cuello de botella): P8 + E4 + EF + tiempos de cambio.
# 14 carros completos; se excluyen C04/C09/C14/C19/C23 (quedaron en WIP) y C10/C15/C20 (continuaron del WIP).
# Fuente: 2.1 Base de Datos Semana AM · Estación 5. Reproduce la línea base de Minitab (media 709.93 s, MR̄ 98.54 s).
CICLO_AM = [(1, 1, 693), (1, 2, 811), (1, 3, 679), (2, 6, 750), (2, 7, 725), (2, 8, 866), (3, 11, 675), (3, 12, 670),
            (3, 13, 576), (4, 16, 718), (4, 17, 718), (4, 18, 578), (5, 21, 760), (5, 22, 720)]
# Semana 3: tiempo de ciclo por carro de la Estación 3 (cuello de botella), en vivo desde el Google Sheet.

# ----------------------------------------------------------------------------- WIP E INVENTARIO (VSM)
# 2.5 Métricas Lean AM (triángulos de inventario) y 4.6 VSM actual (semana 3)
WIP_AM = [("Antes de E1", 13), ("Antes de E2", 2), ("Antes de E3", 4), ("Antes de E4", 11), ("Antes de E5", 136),
          ("Antes de E6", 18)]
WIP_DM = [("Supermercado E1→E2 (Parte 7)", 1), ("Supermercado E2→E3 (P2 · Ens. 2 · P1)", 3), ("Carril FIFO E3→E4", 0)]
DIAS_INV = {  # ubicación: (AM, DM) días de inventario
    "Almacén de materia prima": (4.0, 0.0), "En línea (entre estaciones)": (4.4, 0.4), "Almacén de producto terminado": (0.0, 2.8)}
