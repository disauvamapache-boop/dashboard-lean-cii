# 🏭 Dashboard Lean · Fase ANALIZAR: guía paso a paso

**Columbia Improvement Industry · Proyecto DMAIC Smart Motion Vehicle**

El dashboard lee **directo tu Google Sheet**. Cuando alguien edita un dato, el dashboard se recalcula solo (cada 60 segundos, o al momento con el botón **🔄 Actualizar datos ahora**).

**Ya no necesitas Google Cloud ni llaves.** Solo usarás 2 cuentas gratuitas, y te tomará unos **25 minutos**.

```
Google Sheet (tú editas)  ──►  App en Streamlit (lee el Sheet)  ──►  Enlace web para tu equipo y profesor
```

---

## 📦 Archivos del proyecto

| Archivo | Qué es |
|---|---|
| `app.py` | La app: pantallas, gráficas, tarjetas y exportación |
| `procesamiento.py` | El motor de cálculo: limpia tus datos y calcula todas las métricas |
| `requirements.txt` | Librerías que Streamlit instala solo |
| `assets/logo_cii.png` | Logo de la empresa |
| `assets/carrito.png` | Imagen del producto |
| `.streamlit/config.toml` | Colores de la marca |
| `GUIA_PASO_A_PASO.md` | Esta guía |

---

## PASO 0 · Reemplaza tu Sheet con la base corregida (3 min)

Te entregué `Tiempos_tercera_semana_CORREGIDA.xlsx`. Súbela **encima** de tu Google Sheet actual, para que conserve **el mismo enlace** (el dashboard ya apunta a él):

1. Abre tu Google Sheet.
2. **Archivo → Importar → Subir** → arrastra `Tiempos_tercera_semana_CORREGIDA.xlsx`.
3. En "Ubicación de importación" elige **Reemplazar hoja de cálculo** → **Importar datos**.
4. Revisa que se conserven las pestañas y que aparezca una nueva llamada **Correcciones**, con la bitácora de cada cambio.

> 💡 Antes, por seguridad, haz una copia: **Archivo → Hacer una copia** (nómbrala "respaldo original").

**Qué se corrigió** (todo está en la pestaña *Correcciones*, con la verificación de cada cambio):

| Corrección | Cuántas | Cómo se verificó |
|---|---|---|
| Números que Google guardó como fecha (p. ej. 21.05 → "21 de mayo") | 48 | E3: con la hora de inicio y fin de la espera. E4: contra su "Resumen Estacion 4", donde coinciden exacto. E4 Pruebas: por los decimales de la columna (**verifícalas con su hoja de registro**) |
| "Tiempo neto acumulado" guardado como fecha (p. ej. "año 2744") | 53 | Recalculado (acumulado anterior + neto). Ahora los acumulados de E2 y E3 cuadran fila por fila |
| Números escritos como texto | 1,613 | Mismo valor, ahora como número |
| E3: renumeración desde el "Seguimiento de parte 3" | 81 filas (ciclos 21–40 → 20–39) | Igual que su tabla "Tiempos por Ciclo" |
| E4: fila "Pesado" que estaba en C22 y pertenece a C23 | 1 | C22 tenía 2 y C23 ninguno |
| E4: "Número de ciclo" = número de carro (1–40), como en E1–E3 | 304 filas | Bloques alineados con E4 Pruebas |
| E4: "Día" = día en que el carro salió de E3, y "Fecha" correcta | 18 carros | Un carro no se inspecciona antes de salir de E3 |

**Pendiente** (no se inventaron datos; complétalos con sus hojas de registro si las tienen):
- E4: **C24, C34 y C37** no tienen fila "Pesado". **C33** solo tiene "Pesado".
- E3 registra **39** carros terminados; E4 y E4 Pruebas registran **40**. Falta el ensamble final de C40 en E3.
- E2, ciclo 19: una interrupción sin duración medida.

El dashboard te recuerda estos pendientes en la pestaña **🗂️ Datos**.

---

## PASO 1 · Revisa que el Sheet siga compartido (1 min)

En tu Google Sheet: **Compartir** → **Acceso general** debe decir **"Cualquier persona con el enlace"** con permiso **Lector**. Hoy ya está así; no lo cambies.

> 🔒 **No cambies el nombre de las pestañas** (Estación 1, Estación 2, Estación 3, Estacion 4, E4 Pruebas, Métricas Lean) **ni los encabezados de las columnas**. El dashboard los busca por nombre.

---

## PASO 2 · Sube el código a GitHub (10 min)

1. Crea tu cuenta en **https://github.com** (*Sign up*) y confirma tu correo.
2. **+** (arriba a la derecha) → **New repository**:
   - Nombre: `dashboard-lean-cii`
   - **Private**
   - Marca **Add a README file**
   - **Create repository**
3. **Descomprime** el .zip que te mandé en tu computadora.
4. En tu repositorio: **Add file → Upload files**. Arrastra **a la vez** estos elementos:
   - `app.py`
   - `procesamiento.py`
   - `requirements.txt`
   - la **carpeta** `assets` completa (arrástrala como carpeta; GitHub respeta la carpeta).

   Luego haz clic en **Commit changes**.
5. Para los colores del tema: **Add file → Create new file** → como nombre escribe exactamente `.streamlit/config.toml` → pega el contenido del archivo `config.toml` → **Commit changes**.

✅ Al final, tu repositorio debe verse así:
```
assets/
   carrito.png
   logo_cii.png
.streamlit/
   config.toml
app.py
procesamiento.py
requirements.txt
README.md
```

---

## PASO 3 · Publica en Streamlit (5 min)

1. Entra a **https://share.streamlit.io** → **Continue with GitHub** → autoriza. Si pregunta por repositorios privados, **dale acceso**.
2. **Create app** → desplegar desde **GitHub**.
3. Llena:
   - **Repository:** `tu-usuario/dashboard-lean-cii`
   - **Branch:** `main`
   - **Main file path:** `app.py`
   - **App URL:** por ejemplo `columbia-lean-analizar`
4. **Advanced settings → Python version: 3.12**. **No necesitas Secrets.**
5. **Deploy** y espera de 2 a 4 minutos. ☕

En la barra lateral debe aparecer **🟢 Conectado al Google Sheet**.

**Para compartirla:** como el repositorio es privado, la app arranca privada. Botón **Share** → agrega los correos de tu equipo y de tu profesor.

---

## 🗺️ Dónde está cada cosa que te piden

| Requisito de la fase Análisis | Pestaña | Qué verás |
|---|---|---|
| Tiempo de ciclo por estación (s) | ⏱️ Tiempos | Tabla de estadísticos, cajas por estación y ciclo por carro vs takt |
| Tiempo de fabricación y lead time | ⏱️ Tiempos | Tarjetas y gráfica por carro, con tabla |
| Tiempo de espera, abastecimiento, inspección y empaque | ⏱️ Tiempos | Tarjetas, esperas por causa y desglose de la E4 por carro |
| Paros programados y no programados | ⏱️ Tiempos | Tabla de paros (frecuencia, duración, causa) y duración real de cada jornada |
| Unidades iniciadas, terminadas y conformes | 🏭 Producción | Embudo y producción por día |
| Productividad (piezas/hora) | 🏭 Producción | Productividad diaria vs requerido por takt, y capacidad por estación |
| WIP (piezas) | 🏭 Producción | WIP al cierre de cada día y registro detallado |
| Defectos por tipo y frecuencia | 🔍 Defectos | Pareto de defectos de proceso, defectos por estación y defectos de producto |
| Scrap (piezas y %) | 🔍 Defectos | Tarjeta de scrap / no conformes |
| Retrabajos (cantidad, % y tiempo) | 🔍 Defectos | Tarjetas de retrabajo de producto y en proceso, con tabla |
| Movimientos y transportes (frecuencia, distancia y tiempo) | ♻️ Desperdicios | Tarjetas y tablas |
| Actividades VA / NVA (tiempo y %) | ♻️ Desperdicios | VA vs NVA por actividad y por estación, desperdicios por tipo |

Además:
- **🏠 Resumen ejecutivo:** 8 KPI y **hallazgos que se escriben solos** con los datos actuales.
- **🗂️ Datos:** revisión de calidad de los datos y explorador de tablas con descarga a CSV.
- **⬇️ Exportar:** reporte HTML **sin internet** con todas las gráficas, para respaldo o anexo.

---

## 📐 Cómo se calcula cada métrica (para defenderlas)

| Métrica | Cálculo |
|---|---|
| **Tiempo de ciclo E1–E3** | Suma del "Tiempo neto operación" de todas las operaciones del mismo número de ciclo (carro). Las esperas van aparte. |
| **Tiempo de ciclo E4** | Suma de Pesado, Colocado carrito, Colocado láser, Flexómetro, 2 transportes y empaque del carro. Cada bloque (día, ciclo) de la pestaña es un carro consecutivo C01…C40. |
| **Tiempo de fabricación** | Trabajo neto total del carro (E1 + E2 + E3 + E4). Equivale al TVA de su hoja Métricas Lean. |
| **Lead time** | Desde la primera operación del carro en cualquier estación hasta que termina en E3, más su tiempo en E4. Solo cuenta tiempo dentro de la jornada (si el carro se quedó como WIP, la noche no cuenta). |
| **Espera** | "Tiempo espera (s)" clasificado por causa con las observaciones: abastecimiento (E2 esperando Parte 4 y 5 de E1, búsqueda en kit), interrupciones y E4 esperando carros. |
| **Abastecimiento** | Esperas por material, más "T. reabastecimiento" de la hoja Métricas Lean (hoy, 0 s). |
| **Paros no programados** | Interrupciones registradas ("Interrumpido", "interrupción", falta de material). |
| **Paros programados** | Cierre de cada jornada (fin de turno), con la duración real de cada día vs el plan. |
| **Iniciadas / terminadas / conformes** | Carros con al menos una operación / carros inspeccionados en E4 / CUMPLE = SÍ en E4 Pruebas. |
| **Productividad** | Carros terminados ÷ horas reales de la jornada (de la primera a la última marca de tiempo del día). |
| **WIP** | Piezas en las observaciones que empiezan con "WIP:" (si no se indica cantidad, cuenta 1). |
| **Defectos por tipo** | Palabras clave en "Observaciones", por ejemplo: tornillo corto, tuerca barrida, ajuste con poka-yoke, caída de componentes. |
| **Scrap** | No conformes de E4 Pruebas (15 = 37.5 %), programados a retrabajo. |
| **Retrabajo** | Producto: 15 programados, 0 ejecutados en la semana. En proceso: observaciones con "retrabajo". |
| **Transportes** | Viajes mesa ↔ rampa de la E4 × 115 cm (2 por carro = 2.30 m). |
| **VA / NVA** | VA = fabricación y ensambles (E1–E3). NVA = esperas, transportes, inspección y empaque. |

---

## 🧭 Estructura del dashboard (versión 3)

| Página | Qué contiene |
|---|---|
| 🏠 **Inicio** | Empresa (quiénes somos, misión, visión, valores, 8 pilares, organigrama, empresa 4.0), cliente y reto, índice interactivo |
| ① **Definir** | Project Charter, Formato A3, QFD → CTQ, SIPOC, VSM, diagramas de operaciones y flujo, MRP |
| ② **Medir** | Línea base, Gage R&R, capacidad, estudio de tiempos (se completa con sus entregables) |
| ③ **Analizar** | Causa raíz, X vitales, DCA, correlación, RLM, PCA, Pareto, AMEF (se completa con sus entregables) |
| ④ **Mejorar** | **Pre producción** (DOE, rebalanceo, kanban, 5S, manual visual, ergonomía) y **Post producción** (semana con mejoras, en vivo desde el Google Sheet, con filtro por día) |
| ⑤ **Controlar** | Plan de control, auditoría y control estadístico (se completa con sus entregables) |
| 📊 **Resumen DMAIC** | Antes · Después · Comparativo contra la meta de cada CTQ, con avance en % |

- **🔎 Buscador** (barra lateral, siempre visible): escribe una palabra (takt, scrap, Gage, kanban, CTQ, E3…) y da clic en el resultado.
- **🖥️ Modo presentación** (barra lateral): letra más grande para proyectar.
- **Enlaces directos:** la dirección del navegador cambia según la página (`?p=definir`, `?p=resumen`…), así pueden compartir el link exacto de una sección.

### Archivos del proyecto (versión 3)
`app.py` (navegación) · `ui.py` (estilo) · `datos.py` (lectura del Sheet) · `procesamiento.py` (cálculos) · `buscador.py` · `navegacion.py` · `fase_definir.py` · `pag_post.py` · carpeta `paginas/` (inicio, fases, resumen) · carpeta `fases/` (definir.json) · carpeta `assets/` (imágenes) · `requirements.txt`.

**Para actualizar GitHub:** Add file → Upload files → arrastra **todo el contenido** de la carpeta `dashboard_lean` (archivos y carpetas) → Commit changes.

## ✏️ Personalizar

En GitHub abre `app.py` → ✏️ → cambia las líneas de arriba (`TITULO`, `SUBTITULO`, `EMPRESA`, `SEDE`) → **Commit changes**.

En la barra lateral de la app puedes cambiar **takt (360 s)**, **distancia por transporte (115 cm)** y **jornada planeada (60 min)** sin tocar código.

---

## 🎤 Tips para la defensa

1. Abre la app **5 minutos antes**: si nadie la usó en un rato, "se duerme" y tarda unos segundos en despertar.
2. Lleva el **respaldo offline**: pestaña ⬇️ Exportar → Preparar → Descargar.
3. **El momento "wow":** edita un dato del Sheet frente al jurado, pulsa 🔄 y muestra cómo cambian los KPI y los hallazgos.
4. Si te preguntan por qué el tiempo de fabricación (≈22 min) es mayor que el lead time (≈20 min): **las estaciones fabrican sus partes en paralelo**. El trabajo total se reparte entre 4 personas al mismo tiempo.

---

## 🛠️ Problemas comunes

| Síntoma | Solución |
|---|---|
| "No pude leer el Google Sheet" | Revisa que siga compartido con el enlace (Paso 1). Mientras tanto, sube el Excel desde la barra lateral. |
| No aparece el logo | Falta la carpeta `assets` en GitHub (Paso 2.4). |
| `ModuleNotFoundError` | Falta `requirements.txt` en GitHub. |
| Una gráfica muestra un aviso ⚠️ | Algún dato nuevo vino en un formato raro; revisa la pestaña Datos. El resto del dashboard sigue funcionando. |
| Renombraron una pestaña o columna | Regresa el nombre original. |
