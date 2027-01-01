import io
import json
import re
from datetime import datetime
import altair as alt
from google.oauth2.service_account import Credentials
import gspread
import pandas as pd
import numpy as np
import requests
import streamlit as st
import streamlit.components.v1 as components



st.set_page_config(
    page_title="Monitor DRE - SUNASS",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
    <style>
    html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.stMain, section.main {
        scrollbar-gutter: stable !important;
        overflow-y: scroll !important;
    }
    .block-container { padding-top: 3.2rem; padding-bottom: 2rem; max-width: 98% !important; }
        [data-stale="true"], .stElementContainer[data-stale="true"], div[data-testid="stVerticalBlock"] > div[data-stale="true"] {
        display: none !important;
        visibility: hidden !important;
    }

    div[data-testid="stVerticalBlock"], div[data-testid="stHorizontalBlock"], div[data-testid="column"] {
        transition: none !important;
        animation: none !important;
    }

    div[data-testid="stMetric"] {
        background-color: var(--secondary-background-color);
        border: 1px solid rgba(128, 128, 128, 0.15);
        border-top: 4px solid #3B82F6;
        padding: 12px 14px;
        border-radius: 16px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.04);
    }
 
    div[data-testid="stMetricValue"] {
        font-size: 1.3rem !important;
        font-weight: 800 !important;
    }
    
    div.stButton > button {
        white-space: nowrap !important;
        padding-left: 10px !important;
        padding-right: 10px !important;
    }

    table {
        width: 100% !important;
        border-collapse: separate !important;
        border-spacing: 0 !important;
        border-radius: 12px !important;
        overflow: visible !important;
    }
    table td, table th {
        white-space: normal !important;
        word-wrap: break-word !important;
        text-align: left !important;
        font-size: 0.82rem !important;
        vertical-align: middle !important;
        padding: 8px 8px !important;
    }


    div[data-baseweb="select"] input {
        caret-color: transparent !important;
        pointer-events: none !important;
    }


    @media (max-width: 900px) {
        div[data-testid="stHorizontalBlock"] {
            display: grid !important;
            grid-template-columns: 1fr 1fr !important;
            gap: 0.6rem !important;
        }
        div[data-testid="stHorizontalBlock"] > div {
            width: 100% !important;
            min-width: 0 !important;
        }
    }
    div[data-testid="stSegmentedControl"] button[aria-label*="⛔"] {
        border-color: #7F1D1D !important;
        background-color: rgba(127, 29, 29, 0.12) !important;
        color: #7F1D1D !important;
        font-weight: 700 !important;
    }
    div[data-testid="stSegmentedControl"] button[aria-label*="🚨"] {
        border-color: #DC2626 !important;
        background-color: rgba(239, 68, 68, 0.11) !important;
        color: #B91C1C !important;
        font-weight: 700 !important;
    }
    div[data-testid="stSegmentedControl"] button[aria-label*="⚠️"] {
        border-color: #D97706 !important;
        background-color: rgba(245, 158, 11, 0.13) !important;
        color: #B45309 !important;
        font-weight: 700 !important;
    }
    div[data-testid="stSegmentedControl"] button[aria-label*="🔵"] {
        border-color: #2563EB !important;
        background-color: rgba(37, 99, 235, 0.10) !important;
        color: #1D4ED8 !important;
        font-weight: 600 !important;
    }
    div[data-testid="stSegmentedControl"] button[aria-label*="✅"] {
        border-color: #059669 !important;
        background-color: rgba(16, 185, 129, 0.09) !important;
        color: #047857 !important;
    }
    .sigla-tip {
        position: relative;
        display: inline-block;
        font-weight: 700;
        border-bottom: 1px dotted currentColor;
        cursor: help;
        outline: none;
    }
    .sigla-tip::after {
        content: attr(data-tip);
        position: absolute;
        left: 0;
        bottom: calc(100% + 6px);
        background: #0F172A;
        color: #F8FAFC;
        font-size: 0.72rem;
        font-weight: 600;
        line-height: 1.25;
        padding: 5px 8px;
        border-radius: 6px;
        white-space: nowrap;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.25);
        opacity: 0;
        pointer-events: none;
        transform: translateY(2px);
        transition: opacity 0.14s ease, transform 0.14s ease;
        z-index: 9999;
    }
    .sigla-tip:hover::after,
    .sigla-tip:focus::after {
        opacity: 1;
        transform: translateY(0);
    }
    
    </style>
""", unsafe_allow_html=True)

components.html("""
<script>
(function() {
    const doc = window.parent.document;
    if (doc.getElementById('smart-dropdown-style')) return;

    const style = doc.createElement('style');
    style.id = 'smart-dropdown-style';
    style.innerHTML = `
        div[data-baseweb="popover"] ul[role="listbox"],
        ul[data-testid="stSelectboxVirtualDropdown"] {
            max-height: calc(100vh - 12px) !important;
            overflow-y: auto !important;
        }
    `;
    doc.head.appendChild(style);

    const observer = new MutationObserver(() => {
        const listbox = doc.querySelector('div[data-baseweb="popover"] ul[role="listbox"], ul[data-testid="stSelectboxVirtualDropdown"]');
        if (!listbox) return;

        const rect = listbox.getBoundingClientRect();
        const vh = window.parent.innerHeight;
        const needed = listbox.scrollHeight;
        const spaceBelow = vh - rect.top - 10;

        if (needed > spaceBelow && window.parent.scrollY < 320) {
            const extra = Math.min(needed - spaceBelow + 24, 300);
            window.parent.scrollBy({ top: extra, behavior: 'smooth' });
        }

        setTimeout(() => {
            const r2 = listbox.getBoundingClientRect();
            const avail = Math.max(vh - r2.top - 8, 180);
            listbox.style.maxHeight = avail + 'px';
            listbox.style.overflowY = listbox.scrollHeight > avail ? 'auto' : 'visible';
        }, 60);
    });

    observer.observe(doc.body, { childList: true, subtree: true });
})();
</script>
""", height=0, width=0)



st.subheader("🇵🇪 Monitor Presupuestal y Documental DRE - SUNASS")

NOMBRE_SHEET = "Historial_MEF_SUNASS"

@st.cache_resource
def conectar_gsheets():
    p = "https://"
    g = "googleapis.com"
    s1 = p + "www." + g + "/auth/spreadsheets"
    s2 = p + "www." + g + "/auth/drive"
    info = json.loads(st.secrets["json_crudo"], strict=False)
    info["auth_uri"] = p + "accounts." + "google.com"
    info["token_uri"] = p + "oauth2." + g + "/token"
    creds = Credentials.from_service_account_info(info, scopes=[s1, s2])
    return gspread.authorize(creds).open(NOMBRE_SHEET)

# =====================================================================
# MOTOR DE CLASIFICACIÓN SIGED (81 CATEGORÍAS DE TU POWER QUERY)
# =====================================================================
def clasificar_subtipo_tecnico(txt):
    reglas = [
        (["ptap", "tratamiento del agua", "confiabilidad operativa", "infraestructura de tratamiento"], "29. FISCALIZACIÓN PTAP"),
        (["meta de gestión", "metas de gestión", "fiscalización de metas"], "30. METAS DE GESTIÓN EPS"),
        (["base comercial", "facturación"], "31. BASE COMERCIAL EPS"),
        (["continuidad", "presión"], "32. CONTINUIDAD Y PRESIÓN"),
        (["revisión medio término", "medio término"], "33. REVISIÓN MEDIO TÉRMINO EPS"),
        (["documento técnico", "estudio técnico", "análisis de los factores críticos"], "34. ESTUDIOS TÉCNICOS REGULATORIOS"),
        (["asistencia técnica", "asistencias técnicas"], "35. ASISTENCIA TÉCNICA EPS"),
        (["actualización del prestador", "jass"], "36. ACTUALIZACIÓN PRESTADORES / JASS"),
        (["área de prestación", "socialización del área"], "37. SOCIALIZACIÓN ÁREA PRESTACIÓN"),
        (["costeo abc", "indicadores abc"], "38. COSTEO ABC"),
        (["integración de prestadores", "integración"], "39. INTEGRACIÓN PRESTADORES"),
        (["micromedición", "medidor", "medidores"], "41. MICROMEDICIÓN"),
        (["alcantarillado", "desagüe", "aguas residuales"], "42. ALCANTARILLADO SANITARIO"),
        (["cloración", "cloro", "desinfección"], "43. CLORACIÓN Y DESINFECCIÓN"),
        (["captación", "fuente de agua"], "44. CAPTACIÓN DE AGUA"),
        (["reservorio", "tanque"], "45. RESERVORIOS"),
        (["pozo", "pozos"], "46. POZOS"),
        (["bombeo", "estación de bombeo"], "47. SISTEMAS DE BOMBEO"),
        (["catastro técnico", "catastro"], "48. CATASTRO TÉCNICO"),
        (["redes de distribución", "red de agua"], "49. REDES DE DISTRIBUCIÓN"),
        (["pérdidas de agua", "agua no facturada"], "50. PÉRDIDAS DE AGUA"),
        (["mantenimiento preventivo", "mantenimiento correctivo"], "51. MANTENIMIENTO OPERATIVO"),
        (["laboratorio", "calidad de agua"], "52. CONTROL DE CALIDAD DE AGUA"),
        (["plan de emergencia", "contingencia"], "53. PLANES DE CONTINGENCIA"),
        (["reclamos operacionales", "incidencia operativa"], "54. RECLAMOS OPERACIONALES"),
        (["rehabilitación", "mejoramiento"], "55. REHABILITACIÓN DE INFRAESTRUCTURA"),
        (["ampliación", "expansión"], "56. AMPLIACIÓN DE COBERTURA"),
        (["diagnóstico hidráulico", "modelamiento hidráulico"], "57. MODELAMIENTO HIDRÁULICO"),
        (["sectorización", "macrosector"], "58. SECTORIZACIÓN"),
        (["macro medición", "caudalímetro"], "59. MACROMEDICIÓN"),
        (["presa", "embalse"], "60. FUENTES SUPERFICIALES"),
        (["tarifa técnica", "costos operativos"], "61. COSTOS OPERATIVOS EPS"),
        (["diagnóstico situacional", "evaluación técnica"], "62. DIAGNÓSTICOS TÉCNICOS"),
        (["fiscalización comercial", "usuarios no domésticos"], "63. FISCALIZACIÓN COMERCIAL"),
        (["reposición", "renovación de redes"], "64. REPOSICIÓN DE REDES"),
        (["eficiencia energética", "consumo eléctrico"], "65. EFICIENCIA ENERGÉTICA"),
        (["telemetría", "scada"], "66. TELEMETRÍA Y SCADA"),
        (["interrupción del servicio", "corte del servicio"], "67. INTERRUPCIONES DEL SERVICIO"),
        (["densidad poblacional", "proyección poblacional"], "68. PROYECCIÓN DEMANDA"),
        (["riesgo operacional", "gestión de riesgos"], "69. GESTIÓN DE RIESGOS"),
        (["supervisión técnica", "inspección técnica"], "70. SUPERVISIÓN TÉCNICA"),
        (["rehuso", "reúso"], "71. REÚSO DE AGUAS"),
        (["lodos", "biosólidos"], "72. MANEJO DE LODOS"),
        (["planta de tratamiento residual", "ptar"], "73. PTAR"),
        (["saneamiento rural", "centro poblado"], "74. SANEAMIENTO RURAL"),
        (["indicadores de gestión", "benchmarking"], "75. INDICADORES DE GESTIÓN"),
        (["expediente técnico", "memoria descriptiva"], "76. EXPEDIENTES TÉCNICOS"),
        (["obra paralizada", "reinicio de obra"], "77. OBRAS PARALIZADAS"),
        (["transferencia de infraestructura", "recepción de obra"], "78. TRANSFERENCIA DE INFRAESTRUCTURA"),
        (["cumplimiento normativo", "adecuación normativa"], "79. CUMPLIMIENTO NORMATIVO"),
        (["evaluación residual", "análisis residual"], "80. EVALUACIÓN TÉCNICA ESPECIAL"),
    ]
    for kws, etiqueta in reglas:
        if any(k in txt for k in kws):
            return etiqueta
    return ""

def clasificar_tipo_gestion(row):
    import unicodedata
    txt = str(row.get("Asunto", "")).lower()
    txt_norm = " ".join("".join(c for c in unicodedata.normalize("NFD", txt) if unicodedata.category(c) != "Mn").split())

    areaH = str(row.get("Área remitente", "")).lower()
    areaE = str(row.get("Ubicación Área", "")).lower()
    comentF = str(row.get("Observación", "")).lower()
    proc = str(row.get("Proceso", "")).lower()
    adm = str(row.get("Administrado", "")).lower()
    subtipo = clasificar_subtipo_tecnico(txt)

    esPasaje = any(k in txt for k in ["pasaje", "pasajes", "boleto", "boletos"])
    esViatico = any(k in txt for k in ["viatico", "viático", "viatic", "viátic", "viaje"]) and not ("atencion de viatic" in txt_norm)
    esRendicion = (
        any(k in txt for k in ["rendicion", "rendición", "informe de viáticos"])
        or bool(re.search(r"\bsiaf\s+\d{4}\b", txt))
    )
    esInforme = "informe" in txt
    esDeCuentas = "de cuentas" in txt
    esUT = "ut" in areaE
    esPara = "para" in comentF
    esUC = ("uc" in areaH) or ("uc" in areaE)
    esSIAF = "siaf" in txt
    esEncargo = "encargo" in txt

    esEntregable = (
        ("entregable" in txt or "conformidad" in txt)
        and not (
            "inventario" in txt
            or "acciones orientadas" in txt
            or "conformidades pendientes" in txt
        )
    )


    areas_cont = ["upp", "gg", "oppm", "sdem", "srt", "dre", "ua"]
    kws_cont = [
        "contratacion", "contratación", "servicio de elaboración", "servicio de seguimiento",
        "servicio para", "servicio especializado", "locacion", "locación", "tdr", "requerimiento",
        "condiciones contractuales"
    ]
    excl_cont = [
        "airhsp", "de listado", "personal", "firma", "plan maestro", "requerimiento de informacion",
        "requerimiento de información", "requerimiento urgente", "plan anual de contrataciones",
        "clausula para", "cláusula para", "lineamientos para",
        "lineamiento para", "requerimiento base", "estructura de requerimiento",
        "modificación presupuest", "plaza cas", "entregable",
        "implementacion de recomendaciones", "implementación de recomendaciones", "control posterior"
    ]
    esPAC = (
        ("plan anual de contrataciones" in txt_norm or " pac " in f" {txt_norm} ")
        and not any(e in txt_norm for e in ["airhsp", "terminos de referencia", "términos de referencia"])
    )
    esContratacion = (
        any(a in areaE for a in areas_cont)
        and any(k in txt for k in kws_cont)
        and not any(e in txt for e in excl_cont)
        and not esPAC
    )

    esPeruano = "peruano" in txt
    esCMN = (
        any(k in txt for k in ["cmn", "fase", "inclusión", "exclusión", "cuadro multianual", "de necesidades"])
        and not any(e in txt for e in ["airhsp", "terminos de referencia", "términos de referencia", "cambio de denominación"])
        and not esPAC
    )
    esPlaneamiento = (
        any(k in txt for k in ["plan", "programacion", "programación", "poi", "pei", "memoria"])
        and not any(e in txt for e in [
            "reprogramación", "reporte de avance", "reprogramacion", "vacacion", "servicio",
            "base", "maestro", "inversion", "planta", "asistencia tecnica", "asistencia técnica", "asistencias técnicas"
        ])
        and not esPAC
    )

    esModifPresup = (
        ("modificacion" in txt_norm or "modificación" in txt)
        and any(p in txt_norm for p in ["meta", "presupuest", "generica", "especifica", "partida", "habilitacion", "recurso"])
        and not any(x in txt_norm for x in ["cmn", "cuadro multianual", "pac", "plan anual", "poi", "pei", "plan", "tarif", "estudio"])
    )

    esPresupuesto = (
        any(k in txt for k in [
            "presupuest", "certificacion", "certificación", "ejecucion", "rebaja", "certificado", "ccp",
            "nota modificatoria", "habilitacion", "habilitación"
        ])
        or esModifPresup
        or ("ampliacion" in txt_norm and "pasaje" in txt_norm)
    ) and not any(k in txt for k in ["seguimiento", "mef", "macrofiscal", "inventario", "tarifa", "cuota", "inversiones"])


    if esPasaje and not esPresupuesto:
        return "01. PASAJES", subtipo
    if esUT and esPara and esViatico and not esRendicion and not esInforme and not esPresupuesto:
        return "02. VIÁTICOS", subtipo
    if esUT and not esPara and esViatico and not esRendicion and not esInforme and not esPresupuesto:
        return "02. VIÁTICOS PAGADOS", subtipo
    if esPara and esRendicion and not esDeCuentas and (esSIAF or esUC or esEncargo):
        return "03. RENDICIONES", subtipo
    if esRendicion and not esDeCuentas and (esSIAF or esUC or esPara or esEncargo):
        return "03. RENDICIONES PAGADAS", subtipo
    if esViatico and not esRendicion and not esInforme and not esPresupuesto:
        return "02. VIÁTICOS", subtipo
    if esRendicion and not esDeCuentas:
        return "03. RENDICIONES", subtipo
    if esEntregable:
        return "04. ENTREGABLE", subtipo
    if esPeruano and not esPresupuesto:
        return "05. EL PERUANO", subtipo
    if esPAC:
        return "06. PAC", subtipo
    if esContratacion and not esPresupuesto:
        return "05. CONTRATACIONES", subtipo
    if esCMN:
        return "06. CMN", subtipo
    if esPlaneamiento:
        return "07. PLANEAMIENTO", subtipo
    if esPresupuesto:
        return "08. PRESUPUESTO", subtipo
    if any(k in txt for k in ["gdr", "gestion del rendimiento", "gestión del rendimiento", "reporte de avance", "informe de avance", "rendimiento"]):
        return "09. GDR", subtipo
    if any(k in txt for k in ["teletrabajo", "trabajo remoto"]):
        return "10. TELETRABAJO", subtipo
    if "vacacion" in txt:
        return "11. VACACIONES", subtipo
    if "orh -" in areaH or any(k in txt for k in ["practica", "práctica", "airhsp", "reemplazo", "suplencia"]):
        return "12. RRHH", subtipo
    if "oti" in areaH or "oti" in areaE or any(k in txt for k in ["plataforma", "sistema", "vpn", "siged", "dashboard", "bases de datos", "clustering"]):
        return "13. TECNOLOGÍA", subtipo
    if "constancia de prestacion" in txt_norm:
        return "05. POST CONTRATACIÓN", subtipo
    if "atencion de viatic" in txt_norm or "conformidades pendientes" in txt_norm:
        return "13. GESTIÓN ADMINISTRATIVA", subtipo
    if any(k in txt_norm for k in ["control posterior", "control interno", "contraloria", "oci", "implementacion de recomendaciones"]):
        return "13. CONTROL INTERNO / OCI", subtipo
    if "sedapal" in txt or adm == "serv agua potab y alcant de lima-sedapal(ruc:20100152356)":
        return "14. SEDAPAL", subtipo
    if "rebalanceo" in txt:
        return "15. REBALANCEO", subtipo
    if any(k in txt for k in ["plan maestro", "optimizado", "pmo"]):
        return "16. PMO", subtipo
    if any(k in txt for k in ["actualizacion tarifaria", "actualización tarifaria", "estudio tarifario", "estudios tarifarios"]):
        return "17. ESTUDIO TARIFARIO", subtipo
    if any(k in txt for k in ["tarifa", "tarifas", "estructura tarifaria", "nivel tarifario"]):
        return "18. TARIFAS", subtipo
    if any(k in txt for k in ["ugm", "pequeña ciudad", "pequeñas ciudades"]):
        return "19. PEQUEÑAS CIUDADES", subtipo
    if any(k in txt for k in ["cuota familiar", "cuotas familiares"]):
        return "20. CUOTA FAMILIAR", subtipo
    if any(k in txt for k in ["caracterizacion", "caracterización"]):
        return "21. CARACTERIZACIÓN", subtipo
    if any(k in txt for k in ["área de prestación", "adp"]):
        return "22. ÁREA DE PRESTACIÓN", subtipo
    if any(k in txt for k in ["inversion", "inversión", "inversiones", "proyecto", "pip", "ioarr", "brechas"]):
        return "23. INVERSIONES", subtipo
    if any(k in txt for k in ["contabilidad regulatoria", "oficio", "estado financiero", "balance"]):
        return "24. CONTABILIDAD REGULATORIA", subtipo
    if "pedido" in txt:
        return "25. PEDIDOS EXTERNOS", subtipo
    if " pas " in txt:
        return "26. PAS", subtipo
    if any(k in txt for k in ["apelacion", "apelación"]):
        return "27. APELACIÓN", subtipo
    if "solicitud de acceso" in proc:
        return "28. TRANSPARENCIA", subtipo
    if subtipo:
        return subtipo, subtipo
    return "81. TÉCNICO RESIDUAL", subtipo

def leer_archivo_siged_universal(contenido_bytes, skip_extra=0):
    """Lee archivos .xls binarios, .xlsx o tablas HTML disfrazadas de .xls que entrega SIGED."""
    df_raw = None
    for engine in [None, "xlrd", "openpyxl"]:
        try:
            df_raw = pd.read_excel(io.BytesIO(contenido_bytes), header=None, engine=engine)
            break
        except Exception:
            continue
    if df_raw is None:
        try:
            tablas = pd.read_html(io.BytesIO(contenido_bytes))
            if tablas:
                df_raw = max(tablas, key=len)
        except Exception:
            return pd.DataFrame()

    if df_raw is None or df_raw.empty:
        return pd.DataFrame()

    header_idx = 0
    for idx, row in df_raw.iterrows():
        vals = [str(v).strip().lower() for v in row.values if pd.notna(v)]
        if "número de registro" in vals or "número expediente" in vals or "asunto" in vals:
            header_idx = idx
            break

    df = df_raw.iloc[header_idx + 1:].copy()
    df.columns = [str(c).strip() for c in df_raw.iloc[header_idx].values]
    df = df.loc[:, ~df.columns.str.contains("^nan$|^None$", case=False)]
    return df.reset_index(drop=True)

from concurrent.futures import ThreadPoolExecutor

def extraer_expedientes_en_texto(texto):
    """Detecta códigos tipo 2026-I01-042565 o 2026-E01-104847 dentro de Observaciones o Asuntos."""
    if not texto:
        return []
    return re.findall(r"\b20\d{2}-[A-Za-z0-9]{2,4}-\d{5,7}\b", str(texto).upper())

def descargar_url_siged(tarea):
    etiqueta, url, meta = tarea
    try:
        r = requests.get(url, timeout=35)
        if r.status_code == 200 and len(r.content) > 200:
            df_part = leer_archivo_siged_universal(r.content)
            if not df_part.empty:
                for k, v in meta.items():
                    df_part[k] = v
                return etiqueta, df_part, None
            return etiqueta, pd.DataFrame(), f"{etiqueta}: sin registros"
        return etiqueta, pd.DataFrame(), f"{etiqueta}: HTTP {r.status_code}"
    except Exception as e:
        return etiqueta, pd.DataFrame(), f"{etiqueta}: {str(e)[:40]}"

def descargar_siged_completo_desde_api(anio, exps_gasto=None):
    p = "https://"
    base_exp = p + "api.sunass.gob.pe/api-sgd/reporte/busqueda/expediente"

    tareas = []
    areas = [("DRE", "8"), ("SDEM", "353"), ("SRT", "352")]
    tipos = [("Recibido", "ubicacionHistoricaRecibidoArea"), ("Enviado", "ubicacionHistoricaEnviadoArea")]
    for area_nom, area_cod in areas:
        for tipo_nom, param_area in tipos:
            url = f"{base_exp}?busquedaFechaDesde=01/01/{anio}&busquedaFechaHasta=31/12/{anio}&{param_area}={area_cod}"
            tareas.append((f"SIGED_{area_nom}_{tipo_nom}", url, {"Grupo": "SIGED", "Tipo": tipo_nom, "Área": area_nom}))

    # Descargar en paralelo expedientes enviados y recibidos de UA (45) y ORH (50)
    tareas.append(("UA_Enviado", f"{base_exp}?busquedaFechaDesde=01/01/{anio}&busquedaFechaHasta=31/12/{anio}&ubicacionHistoricaEnviadoArea=45", {"Grupo": "UA", "Tipo": "Enviado", "Área": "UA"}))
    tareas.append(("UA_Recibido", f"{base_exp}?busquedaFechaDesde=01/01/{anio}&busquedaFechaHasta=31/12/{anio}&ubicacionHistoricaRecibidoArea=45", {"Grupo": "UA", "Tipo": "Recibido", "Área": "UA"}))
    tareas.append(("ORH_Enviado", f"{base_exp}?busquedaFechaDesde=01/01/{anio}&busquedaFechaHasta=31/12/{anio}&ubicacionHistoricaEnviadoArea=50", {"Grupo": "ORH", "Tipo": "Enviado", "Área": "ORH"}))
    tareas.append(("ORH_Recibido", f"{base_exp}?busquedaFechaDesde=01/01/{anio}&busquedaFechaHasta=31/12/{anio}&ubicacionHistoricaRecibidoArea=50", {"Grupo": "ORH", "Tipo": "Recibido", "Área": "ORH"}))

    lotes_siged, lotes_ua, lotes_orh, errores = [], [], [], []
    with ThreadPoolExecutor(max_workers=8) as executor:
        for etiqueta, df_res, err in executor.map(descargar_url_siged, tareas):
            if err:
                errores.append(err)
            elif not df_res.empty:
                grp = df_res["Grupo"].iloc[0]
                df_res = df_res.drop(columns=["Grupo"])
                if grp == "SIGED":
                    lotes_siged.append(df_res)
                elif grp == "UA":
                    lotes_ua.append(df_res)
                elif grp == "ORH":
                    lotes_orh.append(df_res)

    if not lotes_siged:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), errores

    df = pd.concat(lotes_siged, ignore_index=True)
    df = df[df["Número de registro"].notna()].copy()
    df["Número de registro"] = df["Número de registro"].astype(str).str.strip().str.upper()
    df = df[df["Número de registro"] != "NÚMERO DE REGISTRO"]
    df = df.drop_duplicates(subset=["Número de registro"], keep="first").reset_index(drop=True)
    clasif = df.apply(clasificar_tipo_gestion, axis=1)
    df["COLUMNA AUXILIAR"] = "1"
    df["TIPO_GESTION"] = [c[0] for c in clasif]
    df["SUBTIPO_TÉCNICO"] = [c[1] for c in clasif]

    # Conjunto completo de UA (Enviados + Recibidos) + planillas de practicantes de ORH (50)
    df_ua = pd.DataFrame()
    if lotes_ua:
        df_ua = pd.concat(lotes_ua, ignore_index=True)
        if "Número de registro" in df_ua.columns:
            df_ua = df_ua[df_ua["Número de registro"].notna()].copy()
            df_ua["Número de registro"] = df_ua["Número de registro"].astype(str).str.strip().str.upper()
            df_ua = df_ua[df_ua["Número de registro"] != "NÚMERO DE REGISTRO"]
            df_ua = df_ua.drop_duplicates(subset=["Número de registro"], keep="first").reset_index(drop=True)

    if lotes_orh:
        df_orh = pd.concat(lotes_orh, ignore_index=True)
        if "Número de registro" in df_orh.columns:
            df_orh = df_orh[df_orh["Número de registro"].notna()].copy()
            df_orh["Número de registro"] = df_orh["Número de registro"].astype(str).str.strip().str.upper()
            df_orh = df_orh[df_orh["Número de registro"] != "NÚMERO DE REGISTRO"]
            asunto_orh = df_orh.get("Asunto", pd.Series("", index=df_orh.index)).fillna("").astype(str).str.lower()
            mask_prac = (
                asunto_orh.str.contains("practic|formativ|subvenc", na=False)
                & asunto_orh.str.contains("planill|pago|subvenc|abono|deveng|propina|estipend", na=False)
            )
            df_orh_prac = df_orh[mask_prac].drop_duplicates(subset=["Número de registro"], keep="first")
            if not df_orh_prac.empty:
                df_ua = pd.concat([df_ua, df_orh_prac], ignore_index=True).drop_duplicates(subset=["Número de registro"], keep="first").reset_index(drop=True)

    return df, df_ua, pd.DataFrame(), errores


    df = pd.concat(lotes_siged, ignore_index=True)
    df = df[df["Número de registro"].notna()].copy()
    df["Número de registro"] = df["Número de registro"].astype(str).str.strip().str.upper()
    df = df[df["Número de registro"] != "NÚMERO DE REGISTRO"]
    df = df.drop_duplicates(subset=["Número de registro"], keep="first").reset_index(drop=True)
    clasif = df.apply(clasificar_tipo_gestion, axis=1)
    df["COLUMNA AUXILIAR"] = "1"
    df["TIPO_GESTION"] = [c[0] for c in clasif]
    df["SUBTIPO_TÉCNICO"] = [c[1] for c in clasif]

    # Preparar base ligera de UA (filtrada solo a expedientes citados en Observaciones o relacionados a pasajes)
    df_ua = pd.DataFrame()
    if lotes_ua:
        df_ua_raw = pd.concat(lotes_ua, ignore_index=True)
        if "Número de registro" in df_ua_raw.columns:
            df_ua_raw = df_ua_raw[df_ua_raw["Número de registro"].notna()].copy()
            df_ua_raw["Número de registro"] = df_ua_raw["Número de registro"].astype(str).str.strip().str.upper()
            df_ua_raw = df_ua_raw.drop_duplicates(subset=["Número de registro"], keep="first")

            exps_citados = set()
            if "Observación" in df.columns:
                for obs in df["Observación"].dropna():
                    exps_citados.update(extraer_expedientes_en_texto(obs))
            if exps_gasto:
                exps_citados.update(exps_gasto)

            mask_pasaje = df_ua_raw["Asunto"].astype(str).str.lower().str.contains("pasaje|boleto|aereo|aéreo|solicitud de pago", na=False)
            df_ua = df_ua_raw[df_ua_raw["Número de registro"].isin(exps_citados) | mask_pasaje].reset_index(drop=True)

    return df, df_ua, pd.DataFrame(), errores

def guardar_dataframe_en_sheet(wb, nombre_hoja, df):
    if df is None or df.empty:
        return
    try:
        ws = wb.worksheet(nombre_hoja)
    except gspread.WorksheetNotFound:
        ws = wb.add_worksheet(title=nombre_hoja, rows=max(len(df) + 50, 500), cols=max(len(df.columns) + 2, 22))
    df_clean = df.fillna("").astype(str)
    ws.clear()
    ws.update([df_clean.columns.tolist()] + df_clean.values.tolist(), value_input_option="RAW")


import time

# =====================================================================
# MOTOR DE ACTUALIZACIÓN MEF + TELEMETRÍA (RÉPLICA DE APPS SCRIPT)
# =====================================================================
def parsear_html_mef_py(html, info, fecha_peru_str):
    salida = []
    if not html:
        return salida
    partes = html.split('value="')
    es_acum = (info["mes"] == "Acumulado")
    for p in partes[1:]:
        valor = p.split('"')[0]
        if re.match(r"^\d+-", valor) and "/" in valor:
            cols = valor.split("/")
            if len(cols) >= 8:
                desc = ""
                if 'aria-label="' in p:
                    aria = p.split('aria-label="')[1].split(',<br>')[0]
                    desc = aria.split(",")[0].strip()
                esp_puntos = cols[0].replace("-", ".")
                esp_completa = f"{esp_puntos} {desc}".strip()
                consulta_realizada = f"{info['meta']} | {info['fuente']} | {info['generica']} | {info['mes']}"
                salida.append([
                    fecha_peru_str, consulta_realizada, info["prog"], info["meta"], info["fuente"], info["generica"],
                    info["mes"], info["anio"], esp_completa,
                    (float(cols[1]) if cols[1] else 0.0) if es_acum else "",
                    (float(cols[2]) if cols[2] else 0.0) if es_acum else "",
                    float(cols[7]) if cols[7] else 0.0,
                    float(cols[3]) if cols[3] else 0.0,
                    float(cols[4]) if cols[4] else 0.0,
                    float(cols[5]) if cols[5] else 0.0,
                    float(cols[6]) if cols[6] else 0.0
                ])
    return salida

def registrar_ejecucion_telemetria(wb, proceso, duracion_seg, filas_proc):
    ahora_lima = pd.Timestamp.now(tz="America/Lima").strftime("%d/%m/%Y %I:%M:%S %p")
    try:
        ws = wb.worksheet("Config_Ejecuciones")
        vals = ws.get_all_values()
    except gspread.WorksheetNotFound:
        ws = wb.add_worksheet(title="Config_Ejecuciones", rows=500, cols=6)
        vals = []
    if not vals:
        headers_cfg = ["Ejecución", "Tiempo (s)", "Fecha y Hora Inicio", "Proceso", "Registros", "Origen"]
        ws.update([headers_cfg], value_input_option="RAW")
        num_ejec = 1
    else:
        num_ejec = len(vals)
    nueva_fila = [num_ejec, round(float(duracion_seg), 6), ahora_lima, proceso, int(filas_proc), "Streamlit Cloud (SUNASS-DRE)"]
    ws.append_row(nueva_fila, value_input_option="USER_ENTERED")

def _fmt_duracion_seg(seg):
    tot = max(0, int(seg))
    h, rem = divmod(tot, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h > 0 else f"{m:02d}:{s:02d}"

from streamlit_js_eval import streamlit_js_eval

def registrar_visita_ip():
    ahora_ts = time.time()
    wb = conectar_gsheets()
    headers_10 = ["N°", "Fecha y Hora (Lima)", "IP Pública", "Ubicación / ISP", "Dispositivo", "Sistema Operativo", "Navegador", "Duración", "SID", "Actividad / Recorrido"]

    # 1. Consultar IP pública real en el navegador (filtra bots/pings que no ejecutan JS)
    if not st.session_state.get("visita_fila_gs"):
        geo_data = streamlit_js_eval(
            js_expressions="""
            (async () => {
                try {
                    const r = await fetch('https://' + 'api.' + 'ipify.' + 'org' + '?format=json');
                    const j = await r.json();
                    return j.ip || '';
                } catch (e) { return ''; }
            })()
            """,
            key="js_get_ip_real"
        )
        if geo_data and isinstance(geo_data, str) and len(geo_data.strip()) >= 7:
            ip_limpia = geo_data.strip()
            try:
                hdrs = dict(st.context.headers)
                ua = hdrs.get("User-Agent", "") or hdrs.get("user-agent", "")
                ua_l = ua.lower()
                so = "Windows 10/11" if "windows nt 10" in ua_l else ("Android" if "android" in ua_l else ("iOS / iPadOS" if ("iphone" in ua_l or "ipad" in ua_l) else ("macOS" if "mac os" in ua_l else ("Linux" if "linux" in ua_l else "Otro SO"))))
                disp = "Móvil / Tablet" if any(k in ua_l for k in ["mobile", "android", "iphone", "ipad"]) else "PC / Escritorio"
                nav = "Edge" if "edg/" in ua_l else ("Chrome" if "chrome/" in ua_l else ("Safari" if "safari/" in ua_l else ("Firefox" if "firefox/" in ua_l else "Otro")))

                ubic_txt = "No disponible"
                try:
                    host_geo = "ipwho." + "is"
                    r_geo = requests.get(f"https://{host_geo}/{ip_limpia}", timeout=4)
                    if r_geo.status_code == 200:
                        g = r_geo.json()
                        if g.get("success"):
                            partes = [g.get("city"), g.get("region"), g.get("country")]
                            loc = ", ".join([x for x in partes if x])
                            isp = g.get("connection", {}).get("isp", "")
                            ubic_txt = f"{loc} ({isp})" if isp else loc
                except Exception:
                    pass

                ahora_lima = pd.Timestamp.now(tz="America/Lima").strftime("%d/%m/%Y %I:%M:%S %p")
                hora_corta = pd.Timestamp.now(tz="America/Lima").strftime("%I:%M:%S %p")
                sid_py = f"py_{int(ahora_ts * 1000)}"
                trail_ini = f"[{hora_corta}] Ingreso al Monitor"

                try:
                    ws = wb.worksheet("Visitas_IP")
                    vals = ws.get_all_values()
                except gspread.WorksheetNotFound:
                    ws = wb.add_worksheet(title="Visitas_IP", rows=1000, cols=10)
                    vals = []

                if not vals:
                    ws.update([headers_10], value_input_option="RAW")
                    fila_nueva, num_v = 2, 1
                else:
                    if len(vals[0]) < 10:
                        ws.update("A1:J1", [headers_10], value_input_option="RAW")
                    fila_nueva, num_v = len(vals) + 1, len(vals)

                ws.append_row([num_v, ahora_lima, ip_limpia, ubic_txt, disp, so, nav, "00:01", sid_py, trail_ini], value_input_option="USER_ENTERED")
                st.session_state["visita_fila_gs"] = fila_nueva
                st.session_state["visita_sid"] = sid_py
                st.session_state["visita_t0"] = ahora_ts
                st.session_state["visita_ult_ping"] = ahora_ts
                st.session_state["visita_trail"] = [trail_ini]
            except Exception:
                pass
        return

    # 2. Actualizar duración en Python cada vez que haya actividad
    try:
        t0_v = st.session_state.get("visita_t0", ahora_ts)
        if ahora_ts - st.session_state.get("visita_ult_ping", 0) >= 10:
            ws = wb.worksheet("Visitas_IP")
            ws.update_cell(st.session_state["visita_fila_gs"], 8, _fmt_duracion_seg(ahora_ts - t0_v))
            st.session_state["visita_ult_ping"] = ahora_ts
    except Exception:
        pass

def registrar_evento_forense(accion):
    fila_gs = st.session_state.get("visita_fila_gs")
    if not fila_gs or not accion:
        return
    try:
        trail = st.session_state.setdefault("visita_trail", [])
        ahora_hhmm = pd.Timestamp.now(tz="America/Lima").strftime("%I:%M:%S %p")
        etiqueta = f"[{ahora_hhmm}] {accion}"
        if trail and trail[-1].endswith(f"] {accion}"):
            return
        trail.append(etiqueta)
        texto_trail = " → ".join(trail[-40:])
        wb = conectar_gsheets()
        ws = wb.worksheet("Visitas_IP")
        ws.update_cell(fila_gs, 10, texto_trail)
    except Exception:
        pass

def capturar_actividad_universal():
    """Detecta automáticamente CUALQUIER cambio en filtros, selectores, buscadores o controles presentes y futuros."""
    if not st.session_state.get("visita_fila_gs"):
        return

    ignorar_prefijos = ("visita_", "js_", "FormSubmitter", "btn_ref_ips", "input_pwd_cfg")
    ignorar_exactos = {"config_autorizado", "ip_real_guardada"}

    etiq_amigables = {
        "fecha_sel": "Corte MEF",
        "unidad_opt": "Unidad MEF",
        "fuente_opt": "Fuente MEF",
        "gen_opt": "Genérica MEF",
        "sel_matriz_td": "Matriz TD",
        "var_td_mensual": "Var. Mensual",
        "buscador_google_siged": "Buscador Global",
        "f_etapa_imp": "Etapa Imputados",
        "f_gen_imp": "Genérica Imputados",
        "f_est_imp": "Estado Imputados",
        "f_txt_imp": "Filtro Imputados",
        "f_rubro_g": "Rubro Por Imputar",
        "f_mes_g": "Mes Por Imputar",
        "f_fec_g": "Fecha Por Imputar",
        "f_orig_g": "Área Por Imputar",
        "f_txt_g": "Filtro Por Imputar",
        "f_tipo_o": "Concepto Diario",
        "f_mes_o": "Mes Diario",
        "f_fec_o": "Fecha Diario",
        "f_orig_o": "Área Diario",
        "f_txt_o": "Filtro Diario",
    }

    snap_prev = st.session_state.get("_forense_prev_snap")
    snap_act = {}
    for k, v in st.session_state.items():
        if k.startswith("_") or k in ignorar_exactos or any(k.startswith(p) for p in ignorar_prefijos):
            continue
        if isinstance(v, (str, int, float, bool)):
            snap_act[k] = str(v).strip()

    if snap_prev is None:
        st.session_state["_forense_prev_snap"] = snap_act
        return

    cambios = []
    for k, val_nuevo in snap_act.items():
        val_ant = snap_prev.get(k)
        if val_ant is not None and val_nuevo != val_ant and val_nuevo != "":
            nombre_campo = etiq_amigables.get(k, k.replace("_", " ").title())
            val_corto = val_nuevo if len(val_nuevo) <= 35 else val_nuevo[:32] + "..."
            cambios.append(f"{nombre_campo}: {val_corto}")

    st.session_state["_forense_prev_snap"] = snap_act
    if cambios:
        registrar_evento_forense(" | ".join(cambios))

registrar_visita_ip()
capturar_actividad_universal()




def ejecutar_actualizacion_mef_completa(anio_sel=None):
    t0 = time.perf_counter()
    wb = conectar_gsheets()
    ahora_lima = pd.Timestamp.now(tz="America/Lima")
    fecha_peru_str = ahora_lima.strftime("%Y-%m-%d")
    mes_num = ahora_lima.month
    dia_num = ahora_lima.day
    anio_str = str(anio_sel or anio_activo)
    meses_nombres = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Setiembre", "Octubre", "Noviembre", "Diciembre"]
    mes_actual_nom = meses_nombres[mes_num - 1]
    mes_ant_num = (mes_num - 1) if mes_num > 1 else 0
    mes_ant_nom = meses_nombres[mes_ant_num - 1] if mes_ant_num > 0 else ""

    meses_consulta = [mes_ant_nom, mes_actual_nom, "Acumulado"] if (dia_num <= 10 and mes_ant_nom) else [mes_actual_nom, "Acumulado"]
    tareas = []
    for meta in ["1", "61", "160"]:
        for fuente in ["RO", "RDR"]:
            for generica in ["2.1", "2.3"]:
                for mes in meses_consulta:
                    cfg = {"prog": "PNSU", "p30": "0082", "p31": "3000858", "p32": "5006199"} if meta in ["1", "160"] else {"prog": "APNOP", "p30": "9002", "p31": "3999999", "p32": "5001145"}
                    f_cod = "1" if fuente == "RO" else "2"
                    g_cod = "5-2-1" if generica == "2.1" else "5-2-3"
                    m_idx = 0 if mes == "Acumulado" else (mes_ant_num if mes == mes_ant_nom else mes_num)
                    mes_param = "" if mes == "Acumulado" else f"&23={m_idx}"
                    host_mef = "apps5." + "mineco." + "gob.pe"
                    ruta_mef = "/transparencia/" + "Navegador/" + "Navegar_7.aspx?"
                    url = (
                        f"https://{host_mef}{ruta_mef}"
                        f"&0=&1=E&2=01&3=021&30={cfg['p30']}&31={cfg['p31']}&32={cfg['p32']}"
                        f"&13=1267-{meta}&24={g_cod}&14={f_cod}{mes_param}&28=&y={anio_str}&cpage=1&psize=400"
                    )
                    tareas.append({"url": url, "prog": cfg["prog"], "meta": meta, "fuente": fuente, "generica": generica, "mes": mes, "anio": int(anio_str)})

    def _fetch_mef(info):
        try:
            r = requests.get(info["url"], timeout=25)
            html = r.text if r.status_code == 200 else ""
            filas = parsear_html_mef_py(html, info, fecha_peru_str)
            valido = (r.status_code == 200 and (len(filas) > 0 or "No se encontraron" in html or (info["mes"] != "Acumulado" and "Ejecución" in html)))
            return info, filas, valido
        except Exception:
            return info, [], False

    lote_acum, lote_mens = [], []
    pendientes = list(tareas)
    for _ in range(3):
        if not pendientes:
            break
        sig_pend = []
        with ThreadPoolExecutor(max_workers=8) as ex:
            for info, filas, ok in ex.map(_fetch_mef, pendientes):
                if not ok:
                    sig_pend.append(info)
                elif info["mes"] == "Acumulado":
                    lote_acum.extend(filas)
                else:
                    lote_mens.extend(filas)
        pendientes = sig_pend

    if len(lote_acum) < 60:
        return False, f"Descarga MEF incompleta ({len(lote_acum)} filas)."

    headers_base = ["Fecha", "ConsultaRealizada", "Programa", "Meta", "Fuente", "Generica", "Mes", "Anio", "EspecificaCompleta", "PIA", "PIM", "Certificacion", "Compromiso", "AtencionMensual", "Devengado", "Girado"]
    mapa_cierre = {
        "Enero": f"{anio_str}-01-31", "Febrero": f"{anio_str}-02-28", "Marzo": f"{anio_str}-03-31",
        "Abril": f"{anio_str}-04-30", "Mayo": f"{anio_str}-05-31", "Junio": f"{anio_str}-06-30",
        "Julio": f"{anio_str}-07-31", "Agosto": f"{anio_str}-08-31", "Setiembre": f"{anio_str}-09-30",
        "Octubre": f"{anio_str}-10-31", "Noviembre": f"{anio_str}-11-30", "Diciembre": f"{anio_str}-12-31"
    }

    def _norm_f(v):
        if isinstance(v, (int, float)) and v > 20000:
            return pd.to_datetime(v, unit="D", origin="1899-12-30").strftime("%Y-%m-%d")
        s = str(v or "").strip().split(" ")[0]
        if re.match(r"^\d{4}-\d{2}-\d{2}$", s):
            return s
        m = re.match(r"^(\d{1,2})\/(\d{1,2})\/(\d{4})$", s)
        return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else s

    def _dedup_sort(rows):
        mp = {}
        for r in rows:
            r[0] = _norm_f(r[0])
            for ix in (2, 3, 4, 5, 6, 8):
                r[ix] = " ".join(str(r[ix] or "").split())
            r[5] = r[5].replace(",", ".")
            k = f"{r[0]}|{r[2]}|{r[3]}|{r[4]}|{r[5]}|{r[6]}|{r[8]}"
            mp[k] = r
        out = list(mp.values())
        out.sort(key=lambda x: (x[0], str(x[1]), str(x[8])))
        return out

    ws_h = wb.worksheet("tblHistorico")
    raw_h = ws_h.get_all_values(value_render_option="UNFORMATTED_VALUE")
    prev_h = []
    for r in raw_h[1:]:
        if len(r) >= 16:
            f_i = mapa_cierre.get(str(r[0]).strip(), _norm_f(r[0]))
            anio_fila_h = str(r[7]).strip().replace(".0", "")
            if f_i and (anio_fila_h != anio_str or f_i != fecha_peru_str):
                r[0] = f_i
                prev_h.append(r[:16])
    hist_act = _dedup_sort(prev_h + lote_acum)
    ws_h.clear()
    ws_h.update([headers_base] + hist_act, value_input_option="USER_ENTERED")

    ws_m = wb.worksheet("tblMensual")
    raw_m = ws_m.get_all_values(value_render_option="UNFORMATTED_VALUE")
    meses_reemp = [mes_ant_nom, mes_actual_nom] if (dia_num <= 10 and mes_ant_nom) else [mes_actual_nom]
    prev_m = [
        r[:16] for r in raw_m[1:]
        if len(r) >= 16 and (
            str(r[7]).strip().replace(".0", "") != anio_str
            or (str(r[6]).strip() not in meses_reemp and str(r[6]).strip() != "")
        )
    ]

    for r in prev_m:
        r[0] = mapa_cierre.get(str(r[0]).strip(), _norm_f(r[0]))
    lote_m_adj = []
    for r in lote_mens:
        rc = list(r)
        if str(rc[6]).strip() != mes_actual_nom and str(rc[6]).strip() in mapa_cierre:
            rc[0] = mapa_cierre[str(rc[6]).strip()]
        lote_m_adj.append(rc)
    mens_act = _dedup_sort(prev_m + lote_m_adj)
    ws_m.clear()
    ws_m.update([headers_base] + mens_act, value_input_option="USER_ENTERED")

    hist_sorted = sorted(hist_act, key=lambda x: (f"{x[2]}|{x[3]}|{x[4]}|{x[5]}|{x[6]}|{x[8]}", x[0]))
    headers_cu = [
        "Fecha", "ConsultaRealizada", "Programa", "Meta", "Fuente", "Generica", "Mes", "Anio", "EspecificaCompleta",
        "PIA", "PIM", "Certificacion", "Compromiso", "AtencionMensual", "Devengado", "Girado",
        "PIM-CERT", "CERT-COMP", "COMP-CM", "CM-DEV", "DEV-GIR", "PIM-DEV", "%Ejec.",
        "Dif_PIA", "Dif_PIM", "Dif_Certificacion", "Dif_Compromiso", "Dif_AtencionMensual", "Dif_Devengado", "Dif_Girado",
        "Dif_PIM-CERT", "Dif_CERT-COMP", "Dif_COMP-CM", "Dif_CM-DEV", "Dif_DEV-GIR", "Dif_PIM-DEV", "Dif_%Ejec.",
        "Fecha.", "PIM.", "Area.", ".PIA", ".PIM", ".Certificacion", ".Compromiso", ".AtencionMensual", ".Devengado", ".Girado",
        ".PIM-CERT", ".CERT-COMP", ".COMP-CM", ".CM-DEV", ".DEV-GIR", ".PIM-DEV", ".%Ejec."
    ]
    var_names = ["PIA", "PIM", "Certificacion", "Compromiso", "AtencionMensual", "Devengado", "Girado", "PIM-CERT", "CERT-COMP", "COMP-CM", "CM-DEV", "DEV-GIR", "PIM-DEV", "%Ejec."]
    filas_cu = []
    prev_k, prev_v = "", None
    for r in hist_sorted:
        k = f"{r[2]}|{r[3]}|{r[4]}|{r[5]}|{r[6]}|{r[8]}"
        pia, pim, cert = float(r[9] or 0), float(r[10] or 0), float(r[11] or 0)
        comp, cm, dev, gir = float(r[12] or 0), float(r[13] or 0), float(r[14] or 0), float(r[15] or 0)
        pct_e = 0.0 if pim == 0 else round((dev / pim) * 100, 2)
        curr = [pia, pim, cert, comp, cm, dev, gir, pim - cert, cert - comp, comp - cm, cm - dev, dev - gir, pim - dev, pct_e]
        difs = list(curr) if (k != prev_k or prev_v is None) else [round(curr[i] - prev_v[i], 2) for i in range(14)]
        prev_k, prev_v = k, curr
        f_fec = "Máxima." if r[0] == fecha_peru_str else "-"
        f_pim = "PIM>0" if pim > 0 else "-"
        f_area = "DRE." if str(r[3]) in ["1", "61"] else "-"
        f_vars = [f".{var_names[i]}" if difs[i] != 0 else "-" for i in range(14)]
        filas_cu.append(r[:9] + curr + difs + [f_fec, f_pim, f_area] + f_vars)

    filas_cu.sort(key=lambda x: x[0], reverse=True)
    ws_cu = wb.worksheet("MEF_Consolidado_Unico")
    ws_cu.clear()
    ws_cu.update([headers_cu] + filas_cu, value_input_option="USER_ENTERED")

    dur = time.perf_counter() - t0
    registrar_ejecucion_telemetria(wb, "Actualizar Todo MEF", dur, len(lote_acum))
    return True, f"¡MEF actualizado en {dur:.2f} s ({len(lote_acum)} filas hoy)!"





# =====================================================================
# NAVEGACIÓN PRINCIPAL (PRESUPUESTO MEF vs SIGED & GASTO)
# =====================================================================
OPCIONES_MOD = ["💰 Presupuesto MEF", "📂 SIGED & Gasto"]
OPCIONES_ANIO = [2027, 2026]
if "nav_mod_principal" not in st.session_state:
    mod_url = st.query_params.get("mod", "")
    st.session_state["nav_mod_principal"] = "📂 SIGED & Gasto" if mod_url == "siged" else "💰 Presupuesto MEF"
if "nav_anio_macro" not in st.session_state:
    anio_url = str(st.query_params.get("anio", "")).strip()
    st.session_state["nav_anio_macro"] = int(anio_url) if anio_url in ("2026", "2027") else 2026

def _sync_url_mod():
    sel = st.session_state.get("nav_mod_principal") or "💰 Presupuesto MEF"
    st.query_params["mod"] = "siged" if sel == "📂 SIGED & Gasto" else "mef"
    st.query_params["anio"] = str(st.session_state.get("nav_anio_macro", 2026))
    if "sub" in st.query_params:
        del st.query_params["sub"]

c_mod_top, c_anio_top = st.columns([4.4, 0.9])
with c_mod_top:
    mod_activo = st.segmented_control(
        "Módulo",
        OPCIONES_MOD,
        key="nav_mod_principal",
        on_change=_sync_url_mod,
        label_visibility="collapsed"
    )
with c_anio_top:
    anio_activo = st.selectbox(
        "Año",
        OPCIONES_ANIO,
        key="nav_anio_macro",
        on_change=_sync_url_mod,
        label_visibility="collapsed"
    )
if not mod_activo:
    mod_activo = "💰 Presupuesto MEF"

def hoja_por_anio(nombre_base):
    """Mantiene intactos los nombres 2026 y usa sufijo _2027 para aislar el nuevo ejercicio."""
    return nombre_base if int(anio_activo) == 2026 else f"{nombre_base}_{anio_activo}"

def asegurar_hoja_anio(wb, nombre_base, anio_sel=None):
    """Si falta la hoja del año (ej. GASTO_2027), la crea copiando la fila 1 de cabeceras desde 2026."""
    anio_ref = int(anio_sel or anio_activo)
    hoja_dest = nombre_base if anio_ref == 2026 else f"{nombre_base}_{anio_ref}"
    try:
        return wb.worksheet(hoja_dest)
    except gspread.WorksheetNotFound:
        headers = []
        try:
            headers = wb.worksheet(nombre_base).row_values(1)
        except Exception:
            headers = []
        n_cols = max(len(headers), 10)
        ws_new = wb.add_worksheet(title=hoja_dest, rows=500, cols=n_cols)
        if headers:
            ws_new.update([headers], value_input_option="RAW")
        return ws_new



# =====================================================================
# MÓDULO 1: MONITOR PRESUPUESTAL MEF (INTACTO)
# =====================================================================
if mod_activo == "💰 Presupuesto MEF":



    def mapear_unidad(meta):
        m = str(meta).strip()
        if m == "1":
            return "SRT"
        elif m == "61":
            return "SDEM"
        return f"Meta {m}"

    @st.cache_data(ttl=600)
    def leer_pestana_mef(nombre):
        wb = conectar_gsheets()
        regs = wb.worksheet(nombre).get_all_records(value_render_option='UNFORMATTED_VALUE')
        if not regs:
            return pd.DataFrame()
        df = pd.DataFrame(regs)

        if 'Fecha' in df.columns:
            df['Fecha'] = df['Fecha'].apply(
                lambda x: pd.to_datetime(x, unit='D', origin='1899-12-30').strftime('%Y-%m-%d')
                if isinstance(x, (int, float)) else str(x).strip()
            )
        if 'ConsultaRealizada' in df.columns:
            partes = df['ConsultaRealizada'].astype(str).str.split('|', expand=True)
            df['Meta'] = partes.get(0, '').astype(str).str.strip()
            df['Fuente'] = partes.get(1, '').astype(str).str.strip()
            df['Generica'] = partes.get(2, '').astype(str).str.strip()
            df = df[df['Meta'].isin(['1', '61'])].copy()
            df['Unidad'] = df['Meta'].apply(mapear_unidad)

        num_cols = [
            "PIA", "PIM", "Certificacion", "Compromiso", "AtencionMensual", "Devengado", "Girado",
            "Dif_PIA", "Dif_PIM", "Dif_Certificacion", "Dif_Compromiso", "Dif_AtencionMensual",
            "Dif_Devengado", "Dif_Girado"
        ]
        for c in num_cols:
            if c in df.columns:
                df[c] = pd.to_numeric(df[c], errors='coerce').fillna(0.0)

        return df

    df_cons = leer_pestana_mef("MEF_Consolidado_Unico")
    df_mens = leer_pestana_mef("tblMensual")
    pref_anio = f"{anio_activo}-"
    df_cons = df_cons[df_cons["Fecha"].astype(str).str.startswith(pref_anio)].copy()
    if not df_mens.empty and "Anio" in df_mens.columns:
        df_mens = df_mens[
            df_mens["Anio"].astype(str).str.strip().str.replace(r"\.0$", "", regex=True) == str(anio_activo)
        ].copy()

    


    if df_cons.empty:
        st.info("Ejecuta 'Actualizar Todo MEF (Hoy)' en Google Sheets para cargar los datos.")
        st.stop()

    fechas = sorted(df_cons['Fecha'].unique(), reverse=True)

    if "fecha_sel" not in st.session_state or st.session_state.fecha_sel not in fechas:
        st.session_state.fecha_sel = fechas[0]
    if "unidad_opt" not in st.session_state:
        st.session_state.unidad_opt = "DRE (Global)"
    if "fuente_opt" not in st.session_state:
        st.session_state.fuente_opt = "Todas"
    if "gen_opt" not in st.session_state:
        st.session_state.gen_opt = "2.3 (Sin practicantes)"

    def limpiar_filtros():
        st.session_state.fecha_sel = fechas[0]
        st.session_state.unidad_opt = "DRE (Global)"
        st.session_state.fuente_opt = "Todas"
        st.session_state.gen_opt = "2.3 (Sin practicantes)"

    zona_kpis_mef = st.container()
    zona_filtros_mef = st.container()

    with zona_filtros_mef:
        c_act, c_fec, c_uni, c_fue, c_gen, c_limp = st.columns([0.95, 1.05, 1.15, 0.9, 1.35, 0.85])
        with c_act:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            if st.button("🔄 Actualizar", use_container_width=True, type="primary"):
                st.cache_data.clear()
                st.session_state.pop("fecha_sel", None)
                st.rerun()
        with c_fec:
            fecha_sel = st.selectbox("Fecha de corte", fechas, key="fecha_sel")
        with c_uni:
            unidad_opt = st.selectbox("Unidad Orgánica", ["DRE (Global)", "SRT", "SDEM"], key="unidad_opt")
        with c_fue:
            fuente_opt = st.selectbox("Fuente", ["Todas", "RO", "RDR"], key="fuente_opt")
        with c_gen:
            gen_opt = st.selectbox("Genérica", ["Todas", "2.1", "2.3", "2.3 (Sin practicantes)"], key="gen_opt")            
        with c_limp:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            st.button("🧹 Limpiar", on_click=limpiar_filtros, use_container_width=True)

    if (unidad_opt, fuente_opt, gen_opt) != ("DRE (Global)", "Todas", "Todas"):
        registrar_evento_forense(f"MEF: {unidad_opt} | {fuente_opt} | {gen_opt}")

    def filtrar_unidad(df):
        if unidad_opt == "SRT":
            return df[df['Unidad'] == "SRT"]
        elif unidad_opt == "SDEM":
            return df[df['Unidad'] == "SDEM"]
        return df

    def filtrar_generica(df):
        if gen_opt == "2.1":
            return df[df['Generica'].astype(str).str.startswith("2.1")]
        elif gen_opt == "2.3":
            return df[df['Generica'].astype(str).str.startswith("2.3")]
        elif gen_opt == "2.3 (Sin practicantes)":
            return df[
                (df['Generica'].astype(str).str.startswith("2.3")) &
                (~df['EspecificaCompleta'].astype(str).str.startswith("2.3.2.7.5.2"))
            ]
        return df

    df_fecha = filtrar_generica(df_cons[df_cons['Fecha'] == fecha_sel].copy())
    if fuente_opt != "Todas":
        df_fecha = df_fecha[df_fecha['Fuente'] == fuente_opt]

    df_view = filtrar_unidad(df_fecha)

    if df_view.empty or df_view['PIM'].sum() == 0:
        df_hist_comb = filtrar_generica(filtrar_unidad(df_cons.copy()))
        if fuente_opt != "Todas":
            df_hist_comb = df_hist_comb[df_hist_comb['Fuente'] == fuente_opt]
        df_hist_comb = df_hist_comb[df_hist_comb['PIM'] > 0]
        if not df_hist_comb.empty:
            ultima_fec_valida = df_hist_comb['Fecha'].max()
            df_view = df_hist_comb[df_hist_comb['Fecha'] == ultima_fec_valida]

    pim_tot = df_view['PIM'].sum()
    dev_tot = df_view['Devengado'].sum()
    dif_dev = df_view['Dif_Devengado'].sum()
    pct_tot = (dev_tot / pim_tot * 100) if pim_tot > 0 else 0.0
    saldo_tot = pim_tot - dev_tot

    pct_bar = min(max(pct_tot, 0), 100)
    dt_corte = pd.to_datetime(fecha_sel, errors="coerce")
    mes_corte = dt_corte.month if pd.notna(dt_corte) else 12
    meta_min = 98.0 if mes_corte == 12 else round((mes_corte / 12.0) * 98.0, 1)
    meta_max = 100.0 if mes_corte == 12 else round((mes_corte / 12.0) * 100.0, 1)

    if pct_tot >= meta_min:
        color_estado = "#10B981"
        texto_estado = f"🌟 ¡Excelente ritmo! <b>{unidad_opt}</b> ejecutó el <b>{pct_tot:.1f}%</b> (dentro del rango óptimo {meta_min:.0f}% – {meta_max:.0f}%)."
    elif pct_tot >= (meta_min - 3.0):
        color_estado = "#0EA5E9"
        texto_estado = f"📈 Buen avance: <b>{unidad_opt}</b> lleva <b>{pct_tot:.1f}%</b> (muy cerca de la meta mínima del {meta_min:.0f}%)."
    else:
        color_estado = "#F59E0B"
        texto_estado = f"⚠️ Atención al cierre: <b>{unidad_opt}</b> va en <b>{pct_tot:.1f}%</b> (por debajo del mínimo esperado del {meta_min:.0f}%)."
    
    with zona_kpis_mef:
        st.markdown(f"""
        <div style="background-color: var(--secondary-background-color); border-radius: 14px; padding: 12px 16px; margin: 4px 0 12px 0; border: 1px solid rgba(128,128,128,0.15); box-shadow: 0 4px 12px rgba(0,0,0,0.03);">
            <div style="font-size: 0.92rem; margin-bottom: 6px;">{texto_estado}</div>
            <div style="width: 100%; background-color: rgba(128,128,128,0.2); border-radius: 999px; height: 11px; overflow: hidden;">
                <div style="width: {pct_bar}%; background: linear-gradient(90deg, #3B82F6, {color_estado}); height: 100%; border-radius: 999px;"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        @st.cache_data(ttl=600, show_spinner=False)
        def _leer_gasto_proy_mef(anio_sel):
            try:
                ws_gp = asegurar_hoja_anio(conectar_gsheets(), "GASTO", anio_sel)
                regs_gp = ws_gp.get_all_records(value_render_option="UNFORMATTED_VALUE")
                return pd.DataFrame(regs_gp) if regs_gp else pd.DataFrame()
            except Exception:
                return pd.DataFrame()


        proy_activa = False
        if gen_opt in ("2.3", "2.3 (Sin practicantes)"):
            proy_activa = st.toggle(
                "🎯 Mostrar proyección de cierre (Devengado Neto, % Avance y Saldo PIM)",
                value=False,
                key="chk_proy_cierre_mef"
            )

        k1, k2, k3, k4 = st.columns(4)
        k1.metric(
            f"🎯 Meta (PIM {unidad_opt})",
            f"{pim_tot:,.2f}",
            f"Genérica {gen_opt}" if proy_activa else None,
            delta_color="off"
        )
        k2.metric("🚀 Ya Ejecutado", f"{dev_tot:,.2f}", f"{dif_dev:+,.2f} hoy" if abs(dif_dev) > 0 else "Sin cambio hoy")
        k3.metric("🏆 Avance Total", f"{pct_tot:.2f}%")
        k4.metric("💰 Por Ejecutar", f"{saldo_tot:,.2f}")

        if proy_activa:
            dg_m = _leer_gasto_proy_mef(anio_activo)
            neto_pend_m = 0.0
            if not dg_m.empty:
                if unidad_opt in ("SRT", "SDEM"):
                    prog_m = dg_m.get("Programa", pd.Series("", index=dg_m.index)).fillna("").astype(str).str.upper()
                    dg_m = dg_m[prog_m.str.contains("PNSU|082", na=False) if unidad_opt == "SRT" else prog_m.str.contains("APNOP", na=False)]
                if fuente_opt != "Todas" and "Fuente" in dg_m.columns:
                    dg_m = dg_m[dg_m["Fuente"].fillna("").astype(str).str.strip().str.upper() == fuente_opt]
                if gen_opt == "2.3 (Sin practicantes)":
                    col_gm = "Genérica" if "Genérica" in dg_m.columns else ("Generica" if "Generica" in dg_m.columns else None)
                    if col_gm:
                        dg_m = dg_m[~dg_m[col_gm].fillna("").astype(str).str.lower().str.contains("practic", na=False)]

                est_gm = dg_m.get("GASTO", pd.Series("", index=dg_m.index)).fillna("").astype(str).str.strip().str.upper()
                imp_gm = pd.to_numeric(dg_m.get("Importe.Devengue", 0.0), errors="coerce").fillna(0.0)
                est_rm = dg_m.get("RENDICIÓN", pd.Series("", index=dg_m.index)).fillna("").astype(str).str.strip().str.upper()
                imp_rm = pd.to_numeric(dg_m.get("Importe.Rendición", 0.0), errors="coerce").fillna(0.0)
                s_pdev_m = float(imp_gm[(est_gm == "POR DEVENGAR") & (imp_gm.abs() >= 0.01)].sum())
                s_rpag_m = float(imp_rm[(est_rm == "RENDICIONES POR PAGAR") & (imp_rm.abs() >= 0.01)].sum())
                neto_pend_m = s_pdev_m + s_rpag_m
            else:
                s_pdev_m, s_rpag_m = 0.0, 0.0

            dev_neto_proy = dev_tot + neto_pend_m
            pct_proy = (dev_neto_proy / pim_tot * 100.0) if pim_tot > 0 else 0.0
            saldo_proy = pim_tot - dev_neto_proy

            p0, p1, p2, p3 = st.columns(4)
            p0.metric("🏁 Dev. Neto Proy.", f"{dev_neto_proy:,.2f}", f"{neto_pend_m:+,.2f} pend.", delta_color="off")
            p1.metric(
                "⏳ Proy. por Ejecutar",
                f"{neto_pend_m:,.2f}",
                f"{s_pdev_m:,.2f} dev. / {s_rpag_m:,.2f} T6",
                delta_color="off"
            )
            p2.metric("📈 Avance % Proy.", f"{pct_proy:.2f}%")
            p3.metric("🧾 Saldo PIM Proy.", f"{saldo_proy:,.2f}")



    
    from contextlib import nullcontext

    titulos_tabs_mef = [
        "🔎 Buscador Específica",
        "📌 Resumen",
        "⚡ Movimientos Hoy",
        "🗓️ Evolución Mensual",
        "📐 Matrices Históricas (TD)",
        "🧾 Deuda PIM (FIFO)",
        "⚙️ Config"
    ]

    @st.cache_data(ttl=600, show_spinner=False)
    def leer_devoluciones_pim(anio_sel):
        try:
            ws_d = asegurar_hoja_anio(conectar_gsheets(), "Devoluciones_PIM", anio_sel)
            regs = ws_d.get_all_records(value_render_option="UNFORMATTED_VALUE")
            return pd.DataFrame(regs) if regs else pd.DataFrame()
        except Exception:
            return pd.DataFrame()

    
    def construir_libro_deuda_pim(df_c_base, fec_corte, uni_opt, fue_opt, g_opt, df_dev_man=None):
        def _norm_gen_deuda(val_g, val_esp=""):
            s_g = str(val_g or "").strip()
            if s_g.startswith("2.1"):
                return "2.1"
            if s_g.startswith("2.3"):
                return "2.3"
            s_e = str(val_esp or "").strip()
            if s_e.startswith("2.1"):
                return "2.1"
            if s_e.startswith("2.3"):
                return "2.3"
            return s_g if s_g else "Otra"

        # 1. Identificar la primera fecha histórica de cada clave para excluir aperturas iniciales
        df_all = df_c_base.copy()
        df_all["_Clave_Esp"] = (
            df_all.get("Programa", "").astype(str).str.strip() + "|" +
            df_all.get("Meta", "").astype(str).str.strip() + "|" +
            df_all.get("Fuente", "").astype(str).str.strip() + "|" +
            df_all.get("Generica", "").astype(str).str.strip() + "|" +
            df_all.get("Mes", "").astype(str).str.strip() + "|" +
            df_all.get("EspecificaCompleta", "").astype(str).str.strip()
        )
        primera_fec_clave = df_all.groupby("_Clave_Esp")["Fecha"].min()
        df_all["_Fec_Ini_Clave"] = df_all["_Clave_Esp"].map(primera_fec_clave)

        df_m = df_all[df_all["Fecha"] <= fec_corte].copy()
        if g_opt == "2.1":
            df_m = df_m[df_m["Generica"].astype(str).str.startswith("2.1")]
        elif g_opt == "2.3":
            df_m = df_m[df_m["Generica"].astype(str).str.startswith("2.3")]
        elif g_opt == "2.3 (Sin practicantes)":
            df_m = df_m[
                df_m["Generica"].astype(str).str.startswith("2.3")
                & (~df_m["EspecificaCompleta"].astype(str).str.startswith("2.3.2.7.5.2"))
            ]
        if uni_opt in ("SRT", "SDEM"):
            df_m = df_m[df_m["Unidad"] == uni_opt]
        if fue_opt != "Todas":
            df_m = df_m[df_m["Fuente"] == fue_opt]

        df_m["Dif_PIM"] = pd.to_numeric(df_m["Dif_PIM"], errors="coerce").fillna(0.0)
        df_m = df_m[(df_m["Fecha"] > df_m["_Fec_Ini_Clave"]) & (df_m["Dif_PIM"].abs() >= 0.01)].copy()

        movs = []
        for _, r in df_m.iterrows():
            v = float(r["Dif_PIM"])
            esp_txt = str(r["EspecificaCompleta"])
            movs.append({
                "Fecha": str(r["Fecha"]),
                "Unidad": str(r["Unidad"]),
                "Fuente": str(r["Fuente"]),
                "Genérica": _norm_gen_deuda(r.get("Generica", ""), esp_txt),
                "Tipo": "🔴 Retiro PIM (+Deuda)" if v < 0 else "🟢 Retorno PIM (-Deuda)",
                "Específica / Detalle": esp_txt,
                "Retiro (Deuda +)": abs(v) if v < 0 else 0.0,
                "Abono (-Deuda)": v if v > 0 else 0.0
            })

        # 2. Devoluciones_PIM: solo filas pendientes, asignadas a su Genérica (columna Generica/Genérica o inferida desde Detalle; por defecto 2.3)
        if df_dev_man is not None and not df_dev_man.empty and "Monto" in df_dev_man.columns:
            dd = df_dev_man.copy()
            if "Estado" in dd.columns:
                est_norm = dd["Estado"].fillna("").astype(str).str.strip().str.lower()
                dd = dd[est_norm.isin(["", "pendiente", "por incorporar"])].copy()
            dd["Monto"] = pd.to_numeric(dd["Monto"], errors="coerce").fillna(0.0).abs()
            if "Fecha" in dd.columns:
                dd["Fecha"] = dd["Fecha"].apply(
                    lambda x: pd.to_datetime(x, unit="D", origin="1899-12-30").strftime("%Y-%m-%d")
                    if isinstance(x, (int, float)) else str(x).strip()
                )
            else:
                dd["Fecha"] = fec_corte
            if "Unidad" not in dd.columns:
                dd["Unidad"] = "DRE"
            if "Fuente" not in dd.columns:
                dd["Fuente"] = "Todas"
            if "Detalle" not in dd.columns:
                dd["Detalle"] = "Importe devuelto pendiente de incorporar"
            col_g_dev = "Genérica" if "Genérica" in dd.columns else ("Generica" if "Generica" in dd.columns else None)
            dd["_Gen_Norm"] = dd.apply(
                lambda x: _norm_gen_deuda(x[col_g_dev] if col_g_dev else "", x["Detalle"])
                if (col_g_dev and str(x[col_g_dev]).strip()) or str(x["Detalle"]).strip().startswith(("2.1", "2.3"))
                else "2.3",
                axis=1
            )
            if g_opt == "2.1":
                dd = dd[dd["_Gen_Norm"] == "2.1"]
            elif g_opt in ("2.3", "2.3 (Sin practicantes)"):
                dd = dd[dd["_Gen_Norm"] == "2.3"]
            dd = dd[(dd["Monto"] >= 0.01) & (dd["Fecha"] <= fec_corte)].copy()
            if uni_opt in ("SRT", "SDEM"):
                dd = dd[dd["Unidad"].astype(str).str.strip().str.upper() == uni_opt]
            if fue_opt != "Todas":
                dd = dd[dd["Fuente"].astype(str).str.strip().str.upper() == fue_opt]
            for _, rd in dd.iterrows():
                movs.append({
                    "Fecha": str(rd["Fecha"]),
                    "Unidad": str(rd["Unidad"]).strip(),
                    "Fuente": str(rd["Fuente"]).strip(),
                    "Genérica": str(rd["_Gen_Norm"]),
                    "Tipo": "🔵 Importe Devuelto (-Deuda)",
                    "Específica / Detalle": str(rd["Detalle"]).strip(),
                    "Retiro (Deuda +)": 0.0,
                    "Abono (-Deuda)": float(rd["Monto"])
                })

        if not movs:
            return pd.DataFrame(), pd.DataFrame()

        df_cc = pd.DataFrame(movs).sort_values(
            by=["Fecha", "Genérica", "Unidad", "Fuente", "Específica / Detalle"],
            ascending=[True, True, True, True, True]
        ).reset_index(drop=True)
        df_cc["_Mov_Neto"] = df_cc["Retiro (Deuda +)"] - df_cc["Abono (-Deuda)"]
        df_cc["Deuda Acumulada"] = df_cc.groupby("Genérica")["_Mov_Neto"].cumsum()
        df_cc = df_cc.drop(columns=["_Mov_Neto"])


        # Bolsa FIFO independiente por Genérica (2.1 solo cubre 2.1; 2.3 solo cubre 2.3)
        bolsas_gen = df_cc.groupby("Genérica")["Abono (-Deuda)"].sum().to_dict()
        filas_fifo = []
        for _, rr in df_cc[df_cc["Retiro (Deuda +)"] > 0].iterrows():
            gen_k = rr["Genérica"]
            ret_orig = float(rr["Retiro (Deuda +)"])
            disp = float(bolsas_gen.get(gen_k, 0.0))
            cubierto = min(ret_orig, disp)
            bolsas_gen[gen_k] = max(0.0, disp - cubierto)
            saldo_r = round(ret_orig - cubierto, 2)
            estado_f = "✅ Cubierto" if saldo_r < 0.01 else ("🟡 Parcial" if cubierto >= 0.01 else "🔴 Abierto")
            filas_fifo.append({
                "Fecha Retiro": rr["Fecha"],
                "Unidad": rr["Unidad"],
                "Fuente": rr["Fuente"],
                "Genérica": gen_k,
                "Específica Recortada": rr["Específica / Detalle"],
                "Estado FIFO": estado_f,
                "Retiro Original": ret_orig,
                "Cubierto (FIFO)": cubierto,
                "Saldo Pendiente": saldo_r
            })

        return df_cc.iloc[::-1].reset_index(drop=True), pd.DataFrame(filas_fifo[::-1])


    @st.fragment
    def _render_subtabs_mef():
        sub_mef_url = st.query_params.get("sub", "")
        if "nav_subtab_mef" not in st.session_state:
            st.session_state["nav_subtab_mef"] = sub_mef_url if sub_mef_url in titulos_tabs_mef else titulos_tabs_mef[0]
        elif st.session_state["nav_subtab_mef"] not in titulos_tabs_mef:
            st.session_state["nav_subtab_mef"] = titulos_tabs_mef[0]

        def _sync_url_sub_mef():
            st.query_params["mod"] = "mef"
            if st.session_state.get("nav_subtab_mef"):
                st.query_params["sub"] = st.session_state["nav_subtab_mef"]

        subtab_mef = st.segmented_control(
            "Vista Presupuesto MEF",
            titulos_tabs_mef,
            key="nav_subtab_mef",
            on_change=_sync_url_sub_mef,
            label_visibility="collapsed"
        )
        if not subtab_mef:
            subtab_mef = titulos_tabs_mef[0]

        def _ctx_mef(nombre):
            return nullcontext() if subtab_mef == nombre else None

        tab_busq_mef = _ctx_mef("🔎 Buscador Específica")
        tab_resumen = _ctx_mef("📌 Resumen")
        tab_movs = _ctx_mef("⚡ Movimientos Hoy")
        tab_mes = _ctx_mef("🗓️ Evolución Mensual")
        tab_td = _ctx_mef("📐 Matrices Históricas (TD)")
        tab_deuda_pim = _ctx_mef("🧾 Deuda PIM (FIFO)")
        tab_config_mef = _ctx_mef("⚙️ Config")


        if tab_busq_mef is not None:
            def limpiar_busq_mef():
                st.session_state.buscador_esp_mef = ""
    
            bm_txt, bm_limp = st.columns([5.2, 0.85])
            with bm_txt:
                q_mef = st.text_input(
                    "Buscador Global de Específica MEF",
                    placeholder="🔎 Buscar específica tipo Google: ej. '2.3.2.1.2.1', 'pasajes', 'viáticos', 'locación', 'consultoría'...",
                    key="buscador_esp_mef",
                    label_visibility="collapsed"
                )
            with bm_limp:
                st.button("🧹 Limpiar", on_click=limpiar_busq_mef, use_container_width=True, key="btn_limp_bmef")
    
            if not (q_mef and q_mef.strip()):
                st.info("Escribe el código (`2.3.2.7.11.99`) o una palabra clave de la descripción (`viáticos`, `pasajes`, `tarifas`, `locación`) para ver en un solo lugar su **Corte Actual**, **Movimientos Hoy**, **Evolución Mensual** e **Historial de Variaciones**.")
            else:
                terms_m = [t.strip().lower() for t in q_mef.strip().split() if t.strip()]
    
                def filtrar_por_esp_mef(df_in):
                    if df_in is None or df_in.empty or "EspecificaCompleta" not in df_in.columns:
                        return pd.DataFrame()
                    s_esp = df_in["EspecificaCompleta"].fillna("").astype(str).str.lower()
                    s_esp_sin_pts = s_esp.str.replace(".", "", regex=False)
                    m = pd.Series(True, index=df_in.index)
                    for tk in terms_m:
                        tk_clean = tk.replace(".", "")
                        m &= (s_esp.str.contains(re.escape(tk), na=False) | s_esp_sin_pts.str.contains(re.escape(tk_clean), na=False))
                    return df_in[m].copy()
    
                df_m_corte = filtrar_por_esp_mef(df_view)
                df_m_mens = filtrar_por_esp_mef(filtrar_generica(filtrar_unidad(df_mens.copy())))
                if fuente_opt != "Todas" and not df_m_mens.empty:
                    df_m_mens = df_m_mens[df_m_mens["Fuente"] == fuente_opt]
    
                df_m_hist = filtrar_por_esp_mef(filtrar_generica(filtrar_unidad(df_cons.copy())))
                if fuente_opt != "Todas" and not df_m_hist.empty:
                    df_m_hist = df_m_hist[df_m_hist["Fuente"] == fuente_opt]
                if not df_m_hist.empty:
                    df_m_hist = df_m_hist[df_m_hist["Fecha"] <= fecha_sel]
    
                esps_halladas = sorted(df_m_corte["EspecificaCompleta"].unique().tolist()) if not df_m_corte.empty else (
                    sorted(df_m_hist["EspecificaCompleta"].unique().tolist()) if not df_m_hist.empty else []
                )
    
                if not esps_halladas:
                    st.warning(f"No se encontraron específicas que coincidan con «{q_mef.strip()}» bajo los filtros actuales ({unidad_opt} | {fuente_opt} | {gen_opt}).")
                else:
                    st.caption(f"🔎 Coincidencias para *«{q_mef.strip()}»*: **{len(esps_halladas)}** específica(s) encontrada(s) en **{unidad_opt}**.")
    
                    def _fmt_num_limpio(v, signo=False, suf=""):
                        try:
                            val = float(v)
                        except Exception:
                            return ""
                        if abs(val) < 0.005:
                            return ""
                        return f"{val:+,.2f}{suf}" if signo else f"{val:,.2f}{suf}"
    
                    def _color_var_css(v):
                        try:
                            val = float(v)
                        except Exception:
                            return ""
                        if val > 0.005:
                            return "color: #1D4ED8; font-weight: 700;"
                        if val < -0.005:
                            return "color: #DC2626; font-weight: 700;"
                        return ""
    
                    # 1. BLOQUE CORTE ACTUAL
                    st.markdown(f"<div style='font-weight:700; font-size:0.95rem; margin: 6px 0 6px 0;'>1️⃣ Situación Actual al Corte ({fecha_sel})</div>", unsafe_allow_html=True)
                    if df_m_corte.empty:
                        st.info("Sin registros en el corte actual.")
                    else:
                        cols_corte = ["PIM", "Certificacion", "Compromiso", "AtencionMensual", "Devengado", "Girado"]
                        res_c = df_m_corte.groupby(["Unidad", "Fuente", "EspecificaCompleta"], as_index=False)[cols_corte].sum()
                        res_c["Saldo (PIM-Dev)"] = res_c["PIM"] - res_c["Devengado"]
                        res_c["%Ejec."] = res_c.apply(lambda r: (r["Devengado"] / r["PIM"] * 100) if r["PIM"] > 0 else 0.0, axis=1)
                        tot_c = pd.DataFrame([{
                            "Unidad": "TOTAL", "Fuente": "", "EspecificaCompleta": "",
                            "PIM": res_c["PIM"].sum(), "Certificacion": res_c["Certificacion"].sum(),
                            "Compromiso": res_c["Compromiso"].sum(), "AtencionMensual": res_c["AtencionMensual"].sum(),
                            "Devengado": res_c["Devengado"].sum(), "Girado": res_c["Girado"].sum(),
                            "Saldo (PIM-Dev)": res_c["Saldo (PIM-Dev)"].sum(),
                            "%Ejec.": (res_c["Devengado"].sum() / res_c["PIM"].sum() * 100) if res_c["PIM"].sum() > 0 else 0.0
                        }])
                        res_c_show = pd.concat([res_c, tot_c], ignore_index=True).rename(columns={"EspecificaCompleta": "Específica", "AtencionMensual": "At. Mensual"})
                        fmt_c1 = {c: (lambda x: _fmt_num_limpio(x)) for c in ["PIM", "Certificacion", "Compromiso", "At. Mensual", "Devengado", "Girado", "Saldo (PIM-Dev)"]}
                        fmt_c1["%Ejec."] = lambda x: _fmt_num_limpio(x, False, "%")
                        styler_c = (
                            res_c_show.style
                            .format(fmt_c1)
                            .map(lambda _: "color: #1D4ED8; font-weight: 700;", subset=["%Ejec."])
                            .apply(lambda r: ["background-color: #DBEAFE; color: #1E3A8A; font-weight: 800; border-top: 2px solid #93C5FD;"] * len(r) if r["Unidad"] == "TOTAL" else [""] * len(r), axis=1)
                            .set_table_styles([
                                {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.82rem")]},
                                {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "8px 10px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap")]},
                                {"selector": "th:nth-child(n+4), td:nth-child(n+4)", "props": [("text-align", "right !important"), ("white-space", "nowrap"), ("font-weight", "600")]},
                                {"selector": "td", "props": [("padding", "6px 10px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)")]}
                            ])
                        )
                        st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18); margin-bottom: 10px;'>{styler_c.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)
    
                    # 2. BLOQUE MOVIMIENTOS HOY
                    st.markdown(f"<div style='font-weight:700; font-size:0.95rem; margin: 8px 0 6px 0;'>2️⃣ Movimientos Detectados en el Corte ({fecha_sel})</div>", unsafe_allow_html=True)
                    movs_b = []
                    etapas_b = [("PIM", "PIM", "Dif_PIM"), ("Certificación", "Certificacion", "Dif_Certificacion"), ("Compromiso", "Compromiso", "Dif_Compromiso"), ("At. Mensual", "AtencionMensual", "Dif_AtencionMensual"), ("Devengado", "Devengado", "Dif_Devengado"), ("Girado", "Girado", "Dif_Girado")]
                    for _, rw in df_m_corte.iterrows():
                        for nom_e, c_act, c_dif in etapas_b:
                            if abs(rw[c_dif]) >= 0.01:
                                movs_b.append({"Unidad": rw["Unidad"], "Fuente": rw["Fuente"], "Específica": rw["EspecificaCompleta"], "Rubro": nom_e, "Acumulado": rw[c_act], "Variación": rw[c_dif]})
                    if not movs_b:
                        st.info("Sin variaciones registradas en esta fecha para la específica buscada.")
                    else:
                        df_mb = pd.DataFrame(movs_b)
                        styler_mb = (
                            df_mb.style
                            .format({"Acumulado": "{:,.2f}", "Variación": "{:+,.2f}"})
                            .map(_color_var_css, subset=["Variación"])
                            .set_table_styles([
                                {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.82rem")]},
                                {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "8px 10px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)")]},
                                {"selector": "th:nth-child(n+5), td:nth-child(n+5)", "props": [("text-align", "right !important"), ("white-space", "nowrap"), ("font-weight", "600")]},
                                {"selector": "td", "props": [("padding", "6px 10px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)")]}
                            ])
                        )
                        st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18); margin-bottom: 10px;'>{styler_mb.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)
    
                    # 3. BLOQUE EVOLUCIÓN MENSUAL
                    st.markdown("<div style='font-weight:700; font-size:0.95rem; margin: 8px 0 6px 0;'>3️⃣ Evolución Mensual (Devengado Enero – Diciembre)</div>", unsafe_allow_html=True)
                    if df_m_mens.empty:
                        st.info("Sin datos mensuales registrados para esta específica.")
                    else:
                        orden_meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Setiembre", "Octubre", "Noviembre", "Diciembre"]
                        piv_bm = df_m_mens.pivot_table(index=["Unidad", "Fuente", "EspecificaCompleta"], columns="Mes", values="Devengado", aggfunc="sum", fill_value=0.0)
                        cols_mo = [m for m in orden_meses if m in piv_bm.columns]
                        piv_bm = piv_bm[cols_mo]
                        piv_bm["Total Devengado"] = piv_bm.sum(axis=1)
                        piv_bm = piv_bm.reset_index().rename(columns={"EspecificaCompleta": "Específica"})
                        fila_tot_m = {"Unidad": "TOTAL", "Fuente": "", "Específica": ""}
                        for c_m in cols_mo + ["Total Devengado"]:
                            fila_tot_m[c_m] = piv_bm[c_m].sum()
                        piv_bm_show = pd.concat([piv_bm, pd.DataFrame([fila_tot_m])], ignore_index=True)
    
                        styler_bm = (
                            piv_bm_show.style
                            .format({c: (lambda x: _fmt_num_limpio(x)) for c in cols_mo + ["Total Devengado"]})
                            .apply(lambda r: ["background-color: #DBEAFE; color: #1E3A8A; font-weight: 800; border-top: 2px solid #93C5FD;"] * len(r) if r["Unidad"] == "TOTAL" else [""] * len(r), axis=1)
                            .set_table_styles([
                                {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.81rem")]},
                                {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "8px 9px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap")]},
                                {"selector": "th:nth-child(n+4), td:nth-child(n+4)", "props": [("text-align", "right !important"), ("white-space", "nowrap"), ("font-weight", "600")]},
                                {"selector": "td", "props": [("padding", "6px 9px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)")]}
                            ])
                        )
                        st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18); margin-bottom: 10px;'>{styler_bm.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)
    
                    # 4. BLOQUE HISTORIAL DE VARIACIONES (MATRICES HISTÓRICAS)
                    st.markdown("<div style='font-weight:700; font-size:0.95rem; margin: 8px 0 6px 0;'>4️⃣ Historial de Variaciones (Fechas con Cambios en Matrices Históricas)</div>", unsafe_allow_html=True)
                    if not df_m_hist.empty:
                        cols_difs_h = ["Dif_PIM", "Dif_Certificacion", "Dif_Compromiso", "Dif_AtencionMensual", "Dif_Devengado", "Dif_Girado"]
                        df_h_camb = df_m_hist[df_m_hist[cols_difs_h].abs().sum(axis=1) >= 0.01].copy()
                        if df_h_camb.empty:
                            st.info("Sin variaciones históricas acumuladas para esta específica.")
                        else:
                            df_h_camb = df_h_camb.sort_values(by=["Fecha", "Unidad", "Fuente"], ascending=[False, True, True])
                            cols_h_show = ["Fecha", "Unidad", "Fuente", "EspecificaCompleta"] + cols_difs_h
                            df_h_tab = df_h_camb[cols_h_show].rename(columns={
                                "EspecificaCompleta": "Específica", "Dif_PIM": "Var. PIM", "Dif_Certificacion": "Var. Cert.",
                                "Dif_Compromiso": "Var. Comp.", "Dif_AtencionMensual": "Var. CM",
                                "Dif_Devengado": "Var. Dev.", "Dif_Girado": "Var. Gir."
                            })
                            cols_var_h = ["Var. PIM", "Var. Cert.", "Var. Comp.", "Var. CM", "Var. Dev.", "Var. Gir."]
                            styler_bh = (
                                df_h_tab.style
                                .format({c: (lambda x: _fmt_num_limpio(x, True)) for c in cols_var_h})
                                .map(_color_var_css, subset=cols_var_h)
                                .set_table_styles([
                                    {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.81rem")]},
                                    {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "8px 9px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap")]},
                                    {"selector": "th:nth-child(n+5), td:nth-child(n+5)", "props": [("text-align", "right !important"), ("white-space", "nowrap")]},
                                    {"selector": "td", "props": [("padding", "6px 9px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)")]}
                                ])
                            )
                            st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_bh.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)
    
    
    
        if tab_resumen is not None:
            if df_view.empty:
                st.warning("Sin datos para los filtros seleccionados.")
            else:
                res = df_view.groupby(["Unidad"], as_index=False)[
                    ["PIM", "Certificacion", "Devengado"]
                ].sum()
                res["%Ejec."] = res.apply(lambda r: (r["Devengado"] / r["PIM"] * 100) if r["PIM"] > 0 else 0.0, axis=1)
    
                tot_row = pd.DataFrame([{
                    "Unidad": f"TOTAL {unidad_opt}",
                    "PIM": res["PIM"].sum(),
                    "Certificacion": res["Certificacion"].sum(),
                    "Devengado": res["Devengado"].sum(),
                    "%Ejec.": pct_tot
                }])
                tabla_res = pd.concat([res[["Unidad", "PIM", "Certificacion", "Devengado", "%Ejec."]], tot_row], ignore_index=True)
    
                def fmt_cero_blanco(v, dec=2, suf=""):
                    return "" if abs(v) < 1e-6 else f"{v:,.{dec}f}{suf}"
    
                def estilo_fila_res(row):
                    if str(row["Unidad"]).startswith("TOTAL "):
                        return ["background-color: rgba(59, 130, 246, 0.14); font-weight: 800; border-top: 2px solid rgba(59, 130, 246, 0.45);"] * len(row)
                    return [""] * len(row)
    
                styler_res = (
                    tabla_res.style
                    .format({
                        "PIM": lambda x: fmt_cero_blanco(x),
                        "Certificacion": lambda x: fmt_cero_blanco(x),
                        "Devengado": lambda x: fmt_cero_blanco(x),
                        "%Ejec.": lambda x: fmt_cero_blanco(x, 2, "%")
                    })
                    .apply(estilo_fila_res, axis=1)
                    .set_table_styles([
                        {"selector": "table", "props": [("width", "100%"), ("border-collapse", "collapse"), ("font-size", "0.85rem")]},
                        {"selector": "th", "props": [("background-color", "rgba(59, 130, 246, 0.12)"), ("color", "inherit"), ("font-weight", "700"), ("padding", "9px 12px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)")]},
                        {"selector": "th:nth-child(1)", "props": [("text-align", "left !important")]},
                        {"selector": "th:nth-child(n+2)", "props": [("text-align", "right !important")]},
                        {"selector": "td", "props": [("padding", "7px 12px"), ("border-bottom", "1px solid rgba(128, 128, 128, 0.12)")]},
                        {"selector": "td:nth-child(1)", "props": [("text-align", "left !important"), ("font-weight", "600")]},
                        {"selector": "td:nth-child(n+2)", "props": [("text-align", "right !important")]}
                    ])
                )
                html_res = f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128, 128, 128, 0.18); margin-bottom: 12px;'>{styler_res.hide(axis='index').to_html()}</div>"
                st.markdown(html_res, unsafe_allow_html=True)
    
    
                st.caption("Comparativo visual — Avance ejecutado sobre Meta (PIM) y saldo por ejecutar")
                if unidad_opt == "DRE (Global)":
                    g_unidades = df_fecha.groupby("Unidad", as_index=False)[["PIM", "Certificacion", "Devengado"]].sum()
                    g_dre = pd.DataFrame([{
                        "Unidad": "DRE (Global)",
                        "PIM": df_fecha["PIM"].sum(),
                        "Certificacion": df_fecha["Certificacion"].sum(),
                        "Devengado": df_fecha["Devengado"].sum()
                    }])
                    chart_df = pd.concat([g_dre, g_unidades], ignore_index=True)
                    orden_u = ["DRE (Global)", "SRT", "SDEM"]
                else:
                    chart_df = df_view.groupby("Unidad", as_index=False)[["PIM", "Certificacion", "Devengado"]].sum()
                    orden_u = [unidad_opt]

                chart_df["_Ord_U"] = chart_df["Unidad"].apply(lambda u: orden_u.index(u) if u in orden_u else 99)
                chart_df = chart_df.sort_values("_Ord_U").drop(columns=["_Ord_U"]).reset_index(drop=True)

                tarjetas_res_html = []
                for _, rr_u in chart_df.iterrows():
                    u_nom = str(rr_u["Unidad"])
                    u_pim = float(rr_u["PIM"])
                    u_cert = float(rr_u["Certificacion"])
                    u_dev = float(rr_u["Devengado"])
                    u_saldo = u_pim - u_dev
                    u_pct = (u_dev / u_pim * 100.0) if u_pim > 0 else 0.0
                    u_pct_cert = (u_cert / u_pim * 100.0) if u_pim > 0 else 0.0
                    w_dev = max(0.0, min(100.0, u_pct))
                    w_cert = max(0.0, min(100.0, u_pct_cert))
                    es_glob = (u_nom == "DRE (Global)")
                    cls_card = "rs-card rs-glob" if es_glob else "rs-card"
                    color_bar = "#1D4ED8" if es_glob else "#2563EB"

                    tarjetas_res_html.append(
                        f"<div class='{cls_card}'>"
                        f"<div class='rs-head'>"
                        f"<span class='rs-uni'>{u_nom}</span>"
                        f"<span class='rs-pct' style='color:{color_bar};'>{u_pct:.2f}%</span>"
                        f"</div>"
                        f"<div class='rs-track' title='{u_nom} | PIM: S/ {u_pim:,.2f} | Cert: S/ {u_cert:,.2f} | Dev: S/ {u_dev:,.2f}'>"
                        f"<div class='rs-cert' style='width:{w_cert:.2f}%;'></div>"
                        f"<div class='rs-dev' style='width:{w_dev:.2f}%;background:{color_bar};'></div>"
                        f"</div>"
                        f"<div class='rs-meta'>"
                        f"<span><b>Dev.:</b> S/ {u_dev:,.2f} / <b>PIM:</b> S/ {u_pim:,.2f}</span>"
                        f"<span class='rs-saldo'><b>Por ejecutar:</b> S/ {u_saldo:,.2f}</span>"
                        f"</div>"
                        f"</div>"
                    )

                html_chart_res = (
                    "<style>"
                    ".rs-wrap{display:flex;flex-direction:column;gap:10px;width:100%;margin-top:4px;}"
                    ".rs-card{background:var(--secondary-background-color);border:1px solid rgba(128,128,128,0.16);"
                    "border-radius:12px;padding:11px 14px;box-sizing:border-box;}"
                    ".rs-glob{border-left:4px solid #1D4ED8;}"
                    ".rs-head{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:6px;gap:8px;}"
                    ".rs-uni{font-size:0.88rem;font-weight:800;}"
                    ".rs-pct{font-size:1.05rem;font-weight:800;white-space:nowrap;}"
                    ".rs-track{position:relative;height:14px;width:100%;background:rgba(147,197,253,0.28);"
                    "border-radius:999px;overflow:hidden;}"
                    ".rs-cert{position:absolute;top:0;left:0;bottom:0;background:rgba(59,130,246,0.34);border-radius:999px;}"
                    ".rs-dev{position:absolute;top:0;left:0;bottom:0;border-radius:999px;}"
                    ".rs-meta{display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px;margin-top:6px;"
                    "font-size:0.77rem;opacity:0.88;}"
                    ".rs-saldo{white-space:nowrap;}"
                    "</style>"
                    "<div class='rs-wrap'>"
                    + "".join(tarjetas_res_html)
                    + "</div>"
                )
                st.markdown(html_chart_res, unsafe_allow_html=True)

    
        if tab_movs is not None:
            st.caption(f"Cambios detectados el {fecha_sel}")
            etapas = [
                ("PIM", "PIM", "Dif_PIM"),
                ("Certificación", "Certificacion", "Dif_Certificacion"),
                ("Compromiso", "Compromiso", "Dif_Compromiso"),
                ("At. Mensual", "AtencionMensual", "Dif_AtencionMensual"),
                ("Devengado", "Devengado", "Dif_Devengado"),
                ("Girado", "Girado", "Dif_Girado")
            ]
            movs = []
            for _, row in df_view.iterrows():
                for nombre_etapa, col_act, col_dif in etapas:
                    val_dif = row[col_dif]
                    if abs(val_dif) >= 0.01:
                        movs.append({
                            "Unidad": row["Unidad"],
                            "Fuente": row.get("Fuente", ""),
                            "Específica": row["EspecificaCompleta"],
                            "Rubro": nombre_etapa,
                            "Acumulado": row[col_act],
                            "Variación": val_dif
                        })

    
            if not movs:
                st.info("No se registraron variaciones presupuestales en esta fecha.")
            else:
                df_movs = pd.DataFrame(movs)
                orden_fases = {
                    "PIM": 1,
                    "Certificación": 2,
                    "Compromiso": 3,
                    "At. Mensual": 4,
                    "Devengado": 5,
                    "Girado": 6
                }
                df_movs["_orden_fase"] = df_movs["Rubro"].map(orden_fases).fillna(99)
                df_movs = df_movs.sort_values(
                    by=["_orden_fase", "Variación"],
                    ascending=[True, False]
                ).drop(columns=["_orden_fase"]).reset_index(drop=True)
    
                rubros_disp = ["Todos"] + [r for r in orden_fases.keys() if r in df_movs["Rubro"].unique()]
                rubro_sel = st.selectbox("Filtrar por rubro:", rubros_disp, label_visibility="collapsed")
                if rubro_sel != "Todos":
                    df_movs = df_movs[df_movs["Rubro"] == rubro_sel]
                if not df_movs.empty:
                    df_gmov = df_movs.copy().reset_index(drop=True)
                    df_gmov["Item"] = (
                        df_gmov["Unidad"].astype(str)
                        + " · "
                        + df_gmov["Rubro"].astype(str)
                        + " · "
                        + df_gmov["Específica"].astype(str)
                    )

                    df_gmov["Sentido"] = df_gmov["Variación"].apply(lambda v: "Aumento" if v > 0 else "Disminución")
                    df_gmov["Etiqueta"] = df_gmov.apply(
                        lambda r: (
                            f"{r['Variación']:+,.2f} ({r['Fuente']})"
                            if r["Variación"] > 0
                            else f"({r['Fuente']}) {r['Variación']:+,.2f}"
                        )
                        if str(r.get("Fuente", "")).strip()
                        else f"{r['Variación']:+,.2f}",
                        axis=1
                    )
                    df_gmov["_Orden_Fase"] = df_gmov["Rubro"].map(orden_fases).fillna(99)
                    df_gmov = df_gmov.sort_values(
                        by=["_Orden_Fase", "Variación"],
                        ascending=[True, False]
                    ).reset_index(drop=True)

                    slots_usados = {}
                    claves_slot = []
                    for _, rg in df_gmov.iterrows():
                        base_k = (str(rg["Unidad"]), str(rg["Rubro"]), str(rg["Específica"]))
                        lado = "POS" if float(rg["Variación"]) > 0 else "NEG"
                        fte = str(rg.get("Fuente", "")).strip()
                        lista_s = slots_usados.setdefault(base_k, [])
                        slot_elegido = None
                        for idx_s, info_s in enumerate(lista_s):
                            if lado not in info_s and fte not in info_s.values():
                                info_s[lado] = fte
                                slot_elegido = idx_s
                                break
                        if slot_elegido is None:
                            lista_s.append({lado: fte})
                            slot_elegido = len(lista_s) - 1
                        claves_slot.append((base_k, slot_elegido))

                    df_gmov["_Slot_Key"] = claves_slot
                    orden_slots = (
                        df_gmov.groupby("_Slot_Key", sort=False)
                        .agg(_Ord_Fase=("_Orden_Fase", "min"), _Max_Var=("Variación", "max"))
                        .sort_values(by=["_Ord_Fase", "_Max_Var"], ascending=[True, False])
                        .index.tolist()
                    )

                    mapa_id_slot = {
                        sk: f"{i:03d}|{df_gmov.loc[df_gmov['_Slot_Key'] == sk, 'Item'].iloc[0]}"
                        for i, sk in enumerate(orden_slots)
                    }
                    df_gmov["ID_Fila"] = df_gmov["_Slot_Key"].map(mapa_id_slot)
                    orden_items = [mapa_id_slot[sk] for sk in orden_slots]



                    usar_raiz_mv = st.toggle(
                        "📐 Escala raíz cuadrada (resaltar variaciones menores)",
                        value=False,
                        key="chk_escala_raiz_mv"
                    )
                    max_abs_mv = max(float(df_gmov["Variación"].abs().max()), 0.01)
                    sqrt_max_mv = max(float(max_abs_mv ** 0.5), 0.01)

                    def _ancho_barra_mv(val):
                        av = abs(float(val))
                        if usar_raiz_mv:
                            return max(3.0, min(100.0, (av ** 0.5) / sqrt_max_mv * 100.0))
                        return max(2.0, min(100.0, av / max_abs_mv * 100.0))

                    def _esc_mv(txt):
                        return (
                            str(txt or "")
                            .replace("&", "&amp;")
                            .replace("<", "&lt;")
                            .replace(">", "&gt;")
                            .replace('"', "&quot;")
                        )

                    filas_html_mv = []
                    for sk in orden_slots:
                        sub_sk = df_gmov[df_gmov["_Slot_Key"] == sk]
                        r0 = sub_sk.iloc[0]
                        titulo_item = _esc_mv(r0["Item"])
                        titulo_full = _esc_mv(f"{r0['Unidad']} · {r0['Rubro']} · {r0['Específica']}")

                        neg_rows = sub_sk[sub_sk["Variación"] < 0]
                        pos_rows = sub_sk[sub_sk["Variación"] > 0]

                        lado_izq = ""
                        if not neg_rows.empty:
                            rn = neg_rows.iloc[0]
                            pct_n = _ancho_barra_mv(rn["Variación"])
                            lbl_n = _esc_mv(rn["Etiqueta"])
                            tip_n = _esc_mv(f"{rn['Unidad']} ({rn['Fuente']}) · {rn['Rubro']} · {rn['Específica']} | Var: {rn['Variación']:+,.2f} | Acum: {rn['Acumulado']:,.2f}")
                            lado_izq = (
                                f"<span class='mv-val mv-neg'>{lbl_n}</span>"
                                f"<div class='mv-bar mv-bar-neg' style='width:{pct_n:.2f}%;' title='{tip_n}'></div>"
                            )

                        lado_der = ""
                        if not pos_rows.empty:
                            rp = pos_rows.iloc[0]
                            pct_p = _ancho_barra_mv(rp["Variación"])
                            lbl_p = _esc_mv(rp["Etiqueta"])
                            tip_p = _esc_mv(f"{rp['Unidad']} ({rp['Fuente']}) · {rp['Rubro']} · {rp['Específica']} | Var: {rp['Variación']:+,.2f} | Acum: {rp['Acumulado']:,.2f}")
                            lado_der = (
                                f"<div class='mv-bar mv-bar-pos' style='width:{pct_p:.2f}%;' title='{tip_p}'></div>"
                                f"<span class='mv-val mv-pos'>{lbl_p}</span>"
                            )


                        filas_html_mv.append(
                            f"<div class='mv-row'>"
                            f"<div class='mv-lbl' title='{titulo_full}'>{titulo_item}</div>"
                            f"<div class='mv-track'>"
                            f"<div class='mv-half mv-left'>{lado_izq}</div>"
                            f"<div class='mv-zero'></div>"
                            f"<div class='mv-half mv-right'>{lado_der}</div>"
                            f"</div>"
                            f"</div>"
                        )

                    html_chart_mv = (
                        "<style>"
                        ".mv-wrap{background:var(--secondary-background-color);border:1px solid rgba(128,128,128,0.16);"
                        "border-radius:12px;padding:10px 12px;margin-bottom:10px;width:100%;box-sizing:border-box;}"
                        ".mv-legend{display:flex;gap:14px;font-size:0.74rem;font-weight:600;margin-bottom:6px;opacity:0.85;}"
                        ".mv-dot{display:inline-block;width:9px;height:9px;border-radius:3px;margin-right:4px;vertical-align:middle;}"
                        ".mv-row{display:grid;grid-template-columns:minmax(170px,34%) 1fr;gap:10px;align-items:center;"
                        "padding:3px 0;border-bottom:1px dashed rgba(128,128,128,0.12);}"
                        ".mv-row:last-child{border-bottom:none;}"
                        ".mv-lbl{font-size:0.74rem;line-height:1.25;white-space:normal;overflow-wrap:anywhere;}"
                        ".mv-track{display:grid;grid-template-columns:1fr 1px 1fr;align-items:center;min-height:18px;width:100%;}"
                        ".mv-zero{background:#64748B;height:18px;width:1px;opacity:0.65;}"
                        ".mv-half{display:flex;align-items:center;gap:5px;min-width:0;}"
                        ".mv-left{justify-content:flex-end;padding-right:4px;}"
                        ".mv-right{justify-content:flex-start;padding-left:4px;}"
                        ".mv-bar{height:12px;border-radius:3px;flex-shrink:0;}"
                        ".mv-bar-neg{background:#EF4444;max-width:58%;}"
                        ".mv-bar-pos{background:#2563EB;max-width:58%;}"
                        ".mv-val{font-size:0.70rem;font-weight:700;white-space:nowrap;}"
                        ".mv-neg{color:#DC2626;}.mv-pos{color:#1D4ED8;}"
                        "@media (max-width:760px){"
                        ".mv-row{grid-template-columns:1fr;gap:2px;padding:5px 0;}"
                        ".mv-lbl{font-size:0.72rem;}"
                        ".mv-bar-neg,.mv-bar-pos{max-width:46%;}"
                        ".mv-val{font-size:0.66rem;}"
                        "}"
                        "</style>"
                        "<div class='mv-wrap'>"
                        "<div class='mv-legend'>"
                        "<span><i class='mv-dot' style='background:#2563EB;'></i>Aumento</span>"
                        "<span><i class='mv-dot' style='background:#EF4444;'></i>Disminución</span>"
                        "</div>"
                        + "".join(filas_html_mv)
                        + "</div>"
                    )
                    st.markdown(html_chart_mv, unsafe_allow_html=True)


    
                def color_mov(v):
                    return "color: #2563EB; font-weight: bold;" if v > 0 else "color: #EF4444; font-weight: bold;"
    
                styler_mov = (
                    df_movs.style
                    .format({
                        "Acumulado": "{:,.2f}",
                        "Variación": "{:+,.2f}"
                    })
                    .map(color_mov, subset=["Variación"])
                    .set_table_styles([
                        {"selector": "table", "props": [("width", "100%"), ("border-collapse", "collapse"), ("font-size", "0.84rem")]},
                        {"selector": "th", "props": [("background-color", "rgba(59, 130, 246, 0.12)"), ("color", "inherit"), ("font-weight", "700"), ("padding", "9px 12px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)")]},
                        {"selector": "th:nth-child(-n+3)", "props": [("text-align", "left !important")]},
                        {"selector": "th:nth-child(n+4)", "props": [("text-align", "right !important")]},
                        {"selector": "td", "props": [("padding", "7px 12px"), ("border-bottom", "1px solid rgba(128, 128, 128, 0.12)")]},
                        {"selector": "td:nth-child(-n+3)", "props": [("text-align", "left !important")]},
                        {"selector": "td:nth-child(n+4)", "props": [("text-align", "right !important"), ("font-weight", "600")]}
                    ])
                )
                html_mov = f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128, 128, 128, 0.18);'>{styler_mov.hide(axis='index').to_html()}</div>"
                st.markdown(html_mov, unsafe_allow_html=True)
    
        if tab_mes is not None:
            if df_mens.empty:
                st.info("Sin datos mensuales cargados.")
            else:
                var_m = st.selectbox("Variable mensual", ["Devengado", "Certificacion", "Compromiso", "AtencionMensual", "Girado"], label_visibility="collapsed")
                df_m = filtrar_generica(filtrar_unidad(df_mens.copy()))
                if fuente_opt != "Todas":
                    df_m = df_m[df_m['Fuente'] == fuente_opt]
    
                orden_meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Setiembre", "Octubre", "Noviembre", "Diciembre"]
                res_m = df_m.groupby("Mes", as_index=False)[var_m].sum()
                res_m["Orden"] = res_m["Mes"].apply(lambda m: orden_meses.index(m) if m in orden_meses else 99)
                res_m = res_m.sort_values("Orden").drop(columns=["Orden"]).reset_index(drop=True)
    
                abr_mes_chart = {
                    "Enero": "Ene", "Febrero": "Feb", "Marzo": "Mar", "Abril": "Abr",
                    "Mayo": "May", "Junio": "Jun", "Julio": "Jul", "Agosto": "Ago",
                    "Setiembre": "Set", "Octubre": "Oct", "Noviembre": "Nov", "Diciembre": "Dic"
                }
                orden_abr_chart = [abr_mes_chart[m] for m in orden_meses]
                res_m["Mes_Abr"] = res_m["Mes"].map(abr_mes_chart).fillna(res_m["Mes"])
                res_m["Etiqueta"] = res_m[var_m].apply(lambda v: f"{v / 1000:,.0f}k" if abs(v) >= 1000 else (f"{v:,.0f}" if abs(v) >= 1 else ""))
                max_val_m = float(res_m[var_m].max()) if not res_m.empty else 0.0
                prom_val_m = float(res_m[res_m[var_m] > 0][var_m].mean()) if (res_m[var_m] > 0).any() else 0.0
                res_m["Es_Pico"] = res_m[var_m].apply(lambda v: "Mes pico" if (max_val_m > 0 and abs(v - max_val_m) < 0.01) else "Regular")

                if prom_val_m > 0:
                    mes_pico_nom = res_m.loc[res_m[var_m].idxmax(), "Mes"]
                    st.caption(f"Línea punteada ámbar — **Promedio mensual:** S/ {prom_val_m:,.2f} | **Mes pico:** {mes_pico_nom} (S/ {max_val_m:,.2f})")

                base_escala_m = max(max_val_m * 1.12, prom_val_m * 1.12, 1.0)
                pct_prom_m = max(0.0, min(100.0, prom_val_m / base_escala_m * 100.0)) if prom_val_m > 0 else 0.0

                cols_desk_m = []
                n_pts_m = max(len(res_m), 1)
                x_pad_l, x_pad_r = 22.0, 14.0
                w_svg, h_svg = 360.0, 165.0
                y_top, y_bot = 24.0, 136.0
                span_x = w_svg - x_pad_l - x_pad_r
                span_y = y_bot - y_top

                coords_svg = []
                nodos_svg = []
                for idx_m, (_, rm) in enumerate(res_m.iterrows()):
                    val_i = float(rm[var_m])
                    pct_i = max(1.5, min(100.0, val_i / base_escala_m * 100.0)) if val_i > 0 else 0.0
                    ratio_i = max(0.0, min(1.0, val_i / base_escala_m)) if val_i > 0 else 0.0
                    es_pico_i = (rm["Es_Pico"] == "Mes pico")
                    cls_bar = "mm-fill mm-pico" if es_pico_i else "mm-fill"
                    lbl_k = str(rm["Etiqueta"])
                    mes_abr_i = str(rm["Mes_Abr"])
                    mes_full_i = str(rm["Mes"])
                    tip_i = f"{mes_full_i} · {var_m}: S/ {val_i:,.2f}"

                    cols_desk_m.append(
                        f"<div class='mm-col' title='{tip_i}'>"
                        f"<div class='mm-bar-area'>"
                        f"<div class='{cls_bar}' style='height:{pct_i:.2f}%;'>"
                        f"<span class='mm-top-val'>{lbl_k}</span>"
                        f"</div>"
                        f"</div>"
                        f"<div class='mm-mes'>{mes_abr_i}</div>"
                        f"</div>"
                    )

                    cx = x_pad_l + (span_x * idx_m / max(n_pts_m - 1, 1))
                    cy = y_bot - (ratio_i * span_y)
                    coords_svg.append(f"{cx:.1f},{cy:.1f}")
                    color_pt = "#1D4ED8" if es_pico_i else "#2563EB"
                    radio_pt = "4.6" if es_pico_i else "3.3"
                    txt_svg_val = (
                        f"<text x='{cx:.1f}' y='{cy - 8:.1f}' text-anchor='middle' "
                        f"font-size='8.5' font-weight='700' fill='currentColor'>{lbl_k}</text>"
                        if lbl_k else ""
                    )
                    nodos_svg.append(
                        f"<g><title>{tip_i}</title>"
                        f"<circle cx='{cx:.1f}' cy='{cy:.1f}' r='{radio_pt}' fill='{color_pt}' stroke='#FFFFFF' stroke-width='1.3'/>"
                        f"{txt_svg_val}"
                        f"<text x='{cx:.1f}' y='{h_svg - 8:.1f}' text-anchor='middle' "
                        f"font-size='9' font-weight='700' fill='currentColor' opacity='0.85'>{mes_abr_i}</text>"
                        f"</g>"
                    )

                area_pts = (
                    f"{x_pad_l:.1f},{y_bot:.1f} " + " ".join(coords_svg) + f" {w_svg - x_pad_r:.1f},{y_bot:.1f}"
                    if coords_svg else ""
                )
                y_prom_svg = y_bot - (max(0.0, min(1.0, prom_val_m / base_escala_m)) * span_y)
                prom_svg_line = (
                    f"<line x1='{x_pad_l:.1f}' y1='{y_prom_svg:.1f}' x2='{w_svg - x_pad_r:.1f}' y2='{y_prom_svg:.1f}' "
                    f"stroke='#F59E0B' stroke-width='1.6' stroke-dasharray='5,4'/>"
                    if prom_val_m > 0 else ""
                )
                svg_linea_mob = (
                    f"<svg viewBox='0 0 {w_svg:.0f} {h_svg:.0f}' class='mm-svg'>"
                    f"<line x1='{x_pad_l:.1f}' y1='{y_bot:.1f}' x2='{w_svg - x_pad_r:.1f}' y2='{y_bot:.1f}' "
                    f"stroke='currentColor' stroke-opacity='0.2' stroke-width='1'/>"
                    f"{prom_svg_line}"
                    f"<polygon points='{area_pts}' fill='#3B82F6' fill-opacity='0.14'/>"
                    f"<polyline points='{' '.join(coords_svg)}' fill='none' stroke='#2563EB' stroke-width='2.2' "
                    f"stroke-linecap='round' stroke-linejoin='round'/>"
                    + "".join(nodos_svg)
                    + "</svg>"
                )

                linea_prom_desk = (
                    f"<div class='mm-prom-line' style='bottom:{pct_prom_m:.2f}%;'></div>"
                    if prom_val_m > 0 else ""
                )

                html_chart_mes = (
                    "<style>"
                    ".mm-wrap{background:var(--secondary-background-color);border:1px solid rgba(128,128,128,0.16);"
                    "border-radius:12px;padding:14px 12px 10px 12px;margin-bottom:10px;width:100%;box-sizing:border-box;}"
                    ".mm-desk{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:8px;align-items:end;position:relative;height:230px;padding-top:20px;}"
                    ".mm-prom-wrap{position:absolute;left:0;right:0;top:20px;bottom:24px;pointer-events:none;}"
                    ".mm-prom-line{position:absolute;left:0;right:0;border-top:2px dashed #F59E0B;}"
                    ".mm-col{display:flex;flex-direction:column;align-items:center;height:100%;min-width:0;}"
                    ".mm-bar-area{flex:1;width:100%;display:flex;align-items:flex-end;justify-content:center;}"
                    ".mm-fill{width:72%;max-width:44px;background:#60A5FA;border-radius:7px 7px 0 0;position:relative;}"
                    ".mm-pico{background:#1D4ED8;}"
                    ".mm-top-val{position:absolute;top:-17px;left:50%;transform:translateX(-50%);font-size:0.68rem;font-weight:700;white-space:nowrap;color:var(--text-color);}"
                    ".mm-mes{height:24px;display:flex;align-items:center;font-size:0.74rem;font-weight:700;opacity:0.88;}"
                    ".mm-mob{display:none;}"
                    ".mm-svg{width:100%;height:auto;display:block;color:var(--text-color);}"
                    "@media (max-width:760px){"
                    ".mm-desk{display:none;}"
                    ".mm-mob{display:block;width:100%;}"
                    "}"
                    "</style>"
                    "<div class='mm-wrap'>"
                    "<div class='mm-desk'>"
                    f"<div class='mm-prom-wrap'>{linea_prom_desk}</div>"
                    + "".join(cols_desk_m)
                    + "</div>"
                    f"<div class='mm-mob'>{svg_linea_mob}</div>"
                    "</div>"
                )
                st.markdown(html_chart_mes, unsafe_allow_html=True)




                df_mes_show = res_m[["Mes", var_m]].copy()
                total_anual = df_mes_show[var_m].sum()
                df_mes_show = pd.concat([
                    df_mes_show,
                    pd.DataFrame([{"Mes": "TOTAL ACUMULADO", var_m: total_anual}])
                ], ignore_index=True)
    
                def estilo_fila_mes(row):
                    if str(row["Mes"]) == "TOTAL ACUMULADO":
                        return ["background-color: rgba(59, 130, 246, 0.14); font-weight: 800; border-top: 2px solid rgba(59, 130, 246, 0.45);"] * len(row)
                    return [""] * len(row)
    
                styler_mes = (
                    df_mes_show.style
                    .format({var_m: "{:,.2f}"})
                    .apply(estilo_fila_mes, axis=1)
                    .set_table_styles([
                        {"selector": "table", "props": [("width", "100%"), ("border-collapse", "collapse"), ("font-size", "0.85rem")]},
                        {"selector": "th", "props": [("background-color", "rgba(59, 130, 246, 0.12)"), ("color", "inherit"), ("font-weight", "700"), ("padding", "9px 14px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)")]},
                        {"selector": "th:nth-child(1)", "props": [("text-align", "left !important")]},
                        {"selector": "th:nth-child(2)", "props": [("text-align", "right !important")]},
                        {"selector": "td", "props": [("padding", "7px 14px"), ("border-bottom", "1px solid rgba(128, 128, 128, 0.12)")]},
                        {"selector": "td:nth-child(1)", "props": [("text-align", "left !important")]},
                        {"selector": "td:nth-child(2)", "props": [("text-align", "right !important")]}
                    ])
                )
                html_mes = f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128, 128, 128, 0.18); margin-top: 8px;'>{styler_mes.hide(axis='index').to_html()}</div>"
                st.markdown(html_mes, unsafe_allow_html=True)
    
    
        if tab_td is not None:
            mapa_td = {
                "DIARIO (Corte Actual)": ("DIARIO", "", False),
                "MENSUAL (Ene - Dic)": ("MENSUAL", "", False),
                "PIM": ("Dif_PIM", ".PIM", False),
                "CERT (Certificación)": ("Dif_Certificacion", ".Certificacion", False),
                "COMP (Compromiso)": ("Dif_Compromiso", ".Compromiso", False),
                "CM (Atención Mensual)": ("Dif_AtencionMensual", ".AtencionMensual", False),
                "DEV (Devengado)": ("Dif_Devengado", ".Devengado", False),
                "GIR (Girado)": ("Dif_Girado", ".Girado", False),
                "PIM - CERT": ("Dif_PIM-CERT", ".PIM-CERT", False),
                "CERT - COMP": ("Dif_CERT-COMP", ".CERT-COMP", False),
                "COMP - CM": ("Dif_COMP-CM", ".COMP-CM", False),
                "CM - DEV": ("Dif_CM-DEV", ".CM-DEV", False),
                "DEV - GIR": ("Dif_DEV-GIR", ".DEV-GIR", False),
                "PIM - DEV": ("Dif_PIM-DEV", ".PIM-DEV", False),
                "%Ejec (Avance %)": ("Dif_%Ejec.", ".%Ejec.", True)
            }
    
            sel_td = st.selectbox("Selecciona Tabla Dinámica (Matriz Histórica)", list(mapa_td.keys()), key="sel_matriz_td")
            col_dif, col_flag, es_pct = mapa_td[sel_td]
    
            def render_tabla_td_estilizada(df_show, cols_num, es_var_dif=False, col_base=""):
                for c in cols_num:
                    df_show[c] = df_show[c].apply(lambda v: float("nan") if pd.isna(v) or abs(float(v)) < 0.005 else round(float(v), 2))
    
                def estilo_celda(val, col_name):
                    if pd.isna(val):
                        return "color: transparent;"
                    if col_name == "%Ejec.":
                        return "font-weight: 700; color: #1D4ED8;"
                    if not es_var_dif or col_name in [col_base, "Total General"]:
                        return "font-weight: 600;"
                    if val > 0:
                        return "color: #1D4ED8; font-weight: 700;"
                    if val < 0:
                        return "color: #DC2626; font-weight: 700;"
                    return ""
    
                def sombrear_totales(row):
                    prog_val = str(row["Programa"]).strip()
                    if prog_val == "TOTAL GENERAL":
                        return ["background-color: #DBEAFE; color: #1E3A8A; font-weight: 800; border-top: 2px solid #93C5FD; border-bottom: 2px solid #93C5FD;"] * len(row)
                    if prog_val.startswith("Total "):
                        return ["background-color: #F1F5F9; color: #0F172A; font-weight: 700; border-top: 1px solid #CBD5E1; border-bottom: 1px solid #CBD5E1;"] * len(row)
                    return [""] * len(row)
    
                fmt_dict = {}
                for c in cols_num:
                    fmt_dict[c] = "{:,.2f}%" if (es_pct or c == "%Ejec.") else "{:,.2f}"
    
                styler = df_show.style.format(formatter=fmt_dict, na_rep="")
                styler = styler.apply(sombrear_totales, axis=1)
                for c in cols_num:
                    styler = styler.map(lambda v, col=c: estilo_celda(v, col), subset=[c])
    
                styler = styler.set_table_styles([
                    {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.81rem")]},
                    {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "9px 10px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("text-align", "right !important"), ("white-space", "nowrap !important")]},
                    {"selector": "th:nth-child(1), th:nth-child(2)", "props": [("text-align", "left !important")]},
                    {"selector": "td", "props": [("padding", "6px 10px"), ("text-align", "right !important"), ("border-bottom", "1px solid rgba(128,128,128,0.12)"), ("white-space", "nowrap !important")]},
                    {"selector": "td:nth-child(1)", "props": [("text-align", "left !important"), ("min-width", "105px")]},
                    {"selector": "td:nth-child(2)", "props": [("text-align", "left !important"), ("min-width", "170px"), ("max-width", "340px"), ("white-space", "normal !important")]}
                ])
    
                html_out = f"<div style='overflow-x: auto;  border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler.hide(axis='index').to_html()}</div>"
                st.markdown(html_out, unsafe_allow_html=True)
    
            # -------------------------------------------------------------
            # 1. TD DIARIO (Corte seleccionado arriba)
            # -------------------------------------------------------------
            if col_dif == "DIARIO":
                st.caption(f"Corte presupuestal al **{fecha_sel}** (PIM > 0)")
                df_d_td = df_view[df_view["PIM"] > 0].copy() if not df_view.empty else pd.DataFrame()
                if df_d_td.empty:
                    st.info("Sin partidas con PIM > 0 para los filtros seleccionados.")
                else:
                    cols_rub = ["PIM", "Certificacion", "Compromiso", "AtencionMensual", "Devengado", "Girado"]
                    grp_d = df_d_td.groupby(["Programa", "EspecificaCompleta"], as_index=False)[cols_rub].sum()
    
                    def agregar_brechas_diario(d):
                        d["PIM-CERT"] = d["PIM"] - d["Certificacion"]
                        d["CERT-COMP"] = d["Certificacion"] - d["Compromiso"]
                        d["COMP-CM"] = d["Compromiso"] - d["AtencionMensual"]
                        d["CM-DEV"] = d["AtencionMensual"] - d["Devengado"]
                        d["DEV-GIR"] = d["Devengado"] - d["Girado"]
                        d["PIM-DEV"] = d["PIM"] - d["Devengado"]
                        d["%Ejec."] = d.apply(lambda r: (r["Devengado"] / r["PIM"] * 100) if r["PIM"] > 0 else 0.0, axis=1)
                        return d
    
                    grp_d = agregar_brechas_diario(grp_d)
    
                    filas_d = []
                    for prog, sub in grp_d.groupby("Programa"):
                        for _, r in sub.iterrows():
                            filas_d.append({
                                "Programa": prog, "Específica": r["EspecificaCompleta"],
                                "PIM": r["PIM"], "Certificación": r["Certificacion"],
                                "Compromiso": r["Compromiso"], "At. Mensual": r["AtencionMensual"],
                                "Devengado": r["Devengado"], "Girado": r["Girado"],
                                "PIM-CERT": r["PIM-CERT"], "CERT-COMP": r["CERT-COMP"],
                                "COMP-CM": r["COMP-CM"], "CM-DEV": r["CM-DEV"],
                                "DEV-GIR": r["DEV-GIR"], "PIM-DEV": r["PIM-DEV"],
                                "%Ejec.": r["%Ejec."]
                            })
                        p_pim, p_cert, p_comp = sub["PIM"].sum(), sub["Certificacion"].sum(), sub["Compromiso"].sum()
                        p_cm, p_dev, p_gir = sub["AtencionMensual"].sum(), sub["Devengado"].sum(), sub["Girado"].sum()
                        filas_d.append({
                            "Programa": f"Total {prog}", "Específica": "",
                            "PIM": p_pim, "Certificación": p_cert,
                            "Compromiso": p_comp, "At. Mensual": p_cm,
                            "Devengado": p_dev, "Girado": p_gir,
                            "PIM-CERT": p_pim - p_cert, "CERT-COMP": p_cert - p_comp,
                            "COMP-CM": p_comp - p_cm, "CM-DEV": p_cm - p_dev,
                            "DEV-GIR": p_dev - p_gir, "PIM-DEV": p_pim - p_dev,
                            "%Ejec.": (p_dev / p_pim * 100) if p_pim > 0 else 0.0
                        })
    
                    t_pim, t_cert, t_comp = grp_d["PIM"].sum(), grp_d["Certificacion"].sum(), grp_d["Compromiso"].sum()
                    t_cm, t_dev, t_gir = grp_d["AtencionMensual"].sum(), grp_d["Devengado"].sum(), grp_d["Girado"].sum()
                    filas_d.append({
                        "Programa": "TOTAL GENERAL", "Específica": "",
                        "PIM": t_pim, "Certificación": t_cert,
                        "Compromiso": t_comp, "At. Mensual": t_cm,
                        "Devengado": t_dev, "Girado": t_gir,
                        "PIM-CERT": t_pim - t_cert, "CERT-COMP": t_cert - t_comp,
                        "COMP-CM": t_comp - t_cm, "CM-DEV": t_cm - t_dev,
                        "DEV-GIR": t_dev - t_gir, "PIM-DEV": t_pim - t_dev,
                        "%Ejec.": (t_dev / t_pim * 100) if t_pim > 0 else 0.0
                    })
    
                    df_show_d = pd.DataFrame(filas_d)
                    cols_num_d = [c for c in df_show_d.columns if c not in ["Programa", "Específica"]]
                    render_tabla_td_estilizada(df_show_d, cols_num_d, es_var_dif=False)
    
    
            # -------------------------------------------------------------
            # 2. TD MENSUAL (Enero a Diciembre por Específica)
            # -------------------------------------------------------------
            elif col_dif == "MENSUAL":
                var_td_m = st.selectbox(
                    "Variable mensual a mostrar",
                    ["Devengado", "Certificacion", "Compromiso", "AtencionMensual", "Girado"],
                    key="var_td_mensual",
                    label_visibility="collapsed"
                )
                df_m_td = filtrar_generica(filtrar_unidad(df_mens.copy()))
                if fuente_opt != "Todas":
                    df_m_td = df_m_td[df_m_td["Fuente"] == fuente_opt]
    
                if df_m_td.empty:
                    st.info("Sin datos mensuales para los filtros seleccionados.")
                else:
                    orden_meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Setiembre", "Octubre", "Noviembre", "Diciembre"]
                    piv_m = df_m_td.pivot_table(
                        index=["Programa", "EspecificaCompleta"],
                        columns="Mes",
                        values=var_td_m,
                        aggfunc="sum",
                        fill_value=0.0
                    )
                    cols_m_ord = [m for m in orden_meses if m in piv_m.columns]
                    piv_m = piv_m[cols_m_ord]
                    piv_m = piv_m.loc[piv_m.abs().sum(axis=1) > 0.001]
    
                    if piv_m.empty:
                        st.info("Sin ejecución mensual registrada con los filtros actuales.")
                    else:
                        piv_m["Total General"] = piv_m.sum(axis=1)
                        filas_m = []
                        for prog, sub_m in piv_m.groupby(level=0):
                            for (_, esp), vals in sub_m.iterrows():
                                fd = {"Programa": prog, "Específica": esp}
                                for c in piv_m.columns:
                                    fd[c] = vals[c]
                                filas_m.append(fd)
                            st_m = {"Programa": f"Total {prog}", "Específica": ""}
                            for c in piv_m.columns:
                                st_m[c] = sub_m[c].sum()
                            filas_m.append(st_m)
    
                        tg_m = {"Programa": "TOTAL GENERAL", "Específica": ""}
                        for c in piv_m.columns:
                            tg_m[c] = piv_m[c].sum()
                        filas_m.append(tg_m)
    
                        df_show_m = pd.DataFrame(filas_m)
                        cols_num_m = [c for c in df_show_m.columns if c not in ["Programa", "Específica"]]
                        render_tabla_td_estilizada(df_show_m, cols_num_m, es_var_dif=False)
    
            # -------------------------------------------------------------
            # 3. RESTO DE LAS 13 MATRICES HISTÓRICAS DE VARIACIÓN
            # -------------------------------------------------------------
            else:
                df_td_base = filtrar_generica(filtrar_unidad(df_cons.copy()))
                df_td_base = df_td_base[df_td_base['Fecha'] <= fecha_sel]
                if fuente_opt != "Todas":
                    df_td_base = df_td_base[df_td_base['Fuente'] == fuente_opt]
    
                if es_pct:
                    if df_td_base.empty:
                        st.info(f"No hay datos registrados para **{sel_td}** con los filtros seleccionados.")
                    else:
                        grp_p = df_td_base.groupby(["Programa", "EspecificaCompleta", "Fecha"], as_index=False)[["PIM", "Devengado"]].sum()
                        grp_p["Pct_Real"] = grp_p.apply(lambda r: (r["Devengado"] / r["PIM"] * 100) if r["PIM"] > 0 else 0.0, axis=1)
                        piv_acum = grp_p.pivot(index=["Programa", "EspecificaCompleta"], columns="Fecha", values="Pct_Real").fillna(0.0)
                        cols_fec_ord = sorted(piv_acum.columns, key=lambda f: pd.to_datetime(str(f).strip(), format="mixed", errors="coerce"))
                        piv_acum = piv_acum[cols_fec_ord]
    
                        piv = piv_acum.diff(axis=1)
                        piv.iloc[:, 0] = piv_acum.iloc[:, 0]
                        piv = piv.loc[(piv.abs().sum(axis=1) > 0.001), (piv.abs().sum(axis=0) > 0.001)]
    
                        if piv.empty:
                            st.info(f"Sin variaciones netas para **{sel_td}**.")
                        else:
                            cols_orig_validas = list(piv.columns)
                            piv.columns = [pd.to_datetime(str(c), format="mixed").strftime("%d/%m/%Y") for c in cols_orig_validas]
                            piv["Total General"] = piv_acum[cols_orig_validas[-1]]
    
                            filas_out = []
                            for prog, sub_df in piv.groupby(level=0):
                                for (_, esp), vals in sub_df.iterrows():
                                    fila_d = {"Programa": prog, "Específica": esp}
                                    for c in piv.columns:
                                        fila_d[c] = vals[c]
                                    filas_out.append(fila_d)
    
                                sub_tot = {"Programa": f"Total {prog}", "Específica": ""}
                                df_p_prog = df_td_base[df_td_base["Programa"] == prog].groupby("Fecha")[["PIM", "Devengado"]].sum()
                                s_pct_prog = (df_p_prog["Devengado"] / df_p_prog["PIM"].replace(0, np.nan) * 100).fillna(0.0).reindex(cols_fec_ord, fill_value=0.0)
                                s_dif_prog = s_pct_prog.diff()
                                s_dif_prog.iloc[0] = s_pct_prog.iloc[0]
                                for c_orig, c_fmt in zip(cols_orig_validas, piv.columns[:-1]):
                                    sub_tot[c_fmt] = s_dif_prog.loc[c_orig]
                                sub_tot["Total General"] = s_pct_prog.loc[cols_orig_validas[-1]]
                                filas_out.append(sub_tot)
    
                            tot_gen = {"Programa": "TOTAL GENERAL", "Específica": ""}
                            df_p_tot = df_td_base.groupby("Fecha")[["PIM", "Devengado"]].sum()
                            s_pct_tot = (df_p_tot["Devengado"] / df_p_tot["PIM"].replace(0, np.nan) * 100).fillna(0.0).reindex(cols_fec_ord, fill_value=0.0)
                            s_dif_tot = s_pct_tot.diff()
                            s_dif_tot.iloc[0] = s_pct_tot.iloc[0]
                            for c_orig, c_fmt in zip(cols_orig_validas, piv.columns[:-1]):
                                tot_gen[c_fmt] = s_dif_tot.loc[c_orig]
                            tot_gen["Total General"] = s_pct_tot.loc[cols_orig_validas[-1]]
                            filas_out.append(tot_gen)
    
                            df_td_show = pd.DataFrame(filas_out)
                            cols_num_td = [c for c in df_td_show.columns if c not in ["Programa", "Específica"]]
                            col_dia_cero = cols_num_td[0] if len(cols_num_td) > 0 else ""
                            render_tabla_td_estilizada(df_td_show, cols_num_td, es_var_dif=True, col_base=col_dia_cero)
                else:
                    if col_flag in df_td_base.columns:
                        df_td_base = df_td_base[df_td_base[col_flag].astype(str).str.strip() == col_flag]
    
                    if df_td_base.empty or col_dif not in df_td_base.columns:
                        st.info(f"No hay movimientos registrados para **{sel_td}** con los filtros seleccionados.")
                    else:
                        df_td_base[col_dif] = pd.to_numeric(df_td_base[col_dif], errors="coerce").fillna(0)
                        piv = df_td_base.pivot_table(
                            index=["Programa", "EspecificaCompleta"],
                            columns="Fecha",
                            values=col_dif,
                            aggfunc="sum",
                            fill_value=0.0
                        )
                        cols_fec_ord = sorted(piv.columns, key=lambda f: pd.to_datetime(str(f).strip(), format="mixed", errors="coerce"))
                        piv = piv[cols_fec_ord]
                        piv = piv.loc[(piv.abs().sum(axis=1) > 0.001), (piv.abs().sum(axis=0) > 0.001)]
    
                        if piv.empty:
                            st.info(f"Sin variaciones netas para **{sel_td}**.")
                        else:
                            piv.columns = [pd.to_datetime(str(c), format="mixed").strftime("%d/%m/%Y") for c in piv.columns]
                            piv["Total General"] = piv.sum(axis=1)
    
                            filas_out = []
                            for prog, sub_df in piv.groupby(level=0):
                                for (_, esp), vals in sub_df.iterrows():
                                    fila_d = {"Programa": prog, "Específica": esp}
                                    for c in piv.columns:
                                        fila_d[c] = vals[c]
                                    filas_out.append(fila_d)
                                sub_tot = {"Programa": f"Total {prog}", "Específica": ""}
                                for c in piv.columns:
                                    sub_tot[c] = sub_df[c].sum()
                                filas_out.append(sub_tot)
    
                            tot_gen = {"Programa": "TOTAL GENERAL", "Específica": ""}
                            for c in piv.columns:
                                tot_gen[c] = piv[c].sum()
                            filas_out.append(tot_gen)
    
                            df_td_show = pd.DataFrame(filas_out)
                            cols_num_td = [c for c in df_td_show.columns if c not in ["Programa", "Específica"]]
                            col_dia_cero = cols_num_td[0] if len(cols_num_td) > 0 else ""
                            render_tabla_td_estilizada(df_td_show, cols_num_td, es_var_dif=True, col_base=col_dia_cero)

        if tab_deuda_pim is not None:

            st.markdown("##### 🧾 Cuenta Corriente de Recortes, Retornos y Devoluciones de PIM (FIFO)")

            df_dev_sheet = leer_devoluciones_pim(anio_activo)


            df_cc_pim, df_fifo_pim = construir_libro_deuda_pim(
                df_cons, fecha_sel, unidad_opt, fuente_opt, gen_opt, df_dev_sheet
            )

            if df_cc_pim.empty:
                st.info("No se registran recortes, retornos ni devoluciones pendientes de PIM con los filtros actuales.")
            else:
                tot_ret = float(df_cc_pim["Retiro (Deuda +)"].sum())
                tot_ret_pim = float(df_cc_pim.loc[df_cc_pim["Tipo"] == "🟢 Retorno PIM (-Deuda)", "Abono (-Deuda)"].sum())
                tot_dev_man = float(df_cc_pim.loc[df_cc_pim["Tipo"] == "🔵 Importe Devuelto (-Deuda)", "Abono (-Deuda)"].sum())
                saldo_deuda = tot_ret - (tot_ret_pim + tot_dev_man)

                dc1, dc2, dc3, dc4 = st.columns(4)
                dc1.metric("🔴 Total Retiros PIM", f"S/ {tot_ret:,.2f}")
                dc2.metric("🟢 Retornos al PIM", f"S/ {tot_ret_pim:,.2f}")
                dc3.metric("🔵 Devueltos Pendientes", f"S/ {tot_dev_man:,.2f}")
                dc4.metric("⚖️ Deuda Neta Total", f"S/ {saldo_deuda:,.2f}")
                df_wf_src = df_cc_pim.copy()
                df_wf_src["_Delta"] = df_wf_src["Abono (-Deuda)"] - df_wf_src["Retiro (Deuda +)"]
                grp_wf = (
                    df_wf_src.groupby("Fecha", as_index=False)["_Delta"]
                    .sum()
                    .sort_values("Fecha", ascending=True)
                )
                grp_wf = grp_wf[grp_wf["_Delta"].abs() >= 0.01].reset_index(drop=True)

                if not grp_wf.empty:
                    pim_ini_wf = float(pim_tot) - float(grp_wf["_Delta"].sum())
                    filas_wf = [{
                        "Paso": "PIM Base",
                        "Inicio": 0.0,
                        "Fin": pim_ini_wf,
                        "Delta": pim_ini_wf,
                        "Tipo": "Base / Cierre"
                    }]
                    acum_wf = pim_ini_wf
                    for _, rw in grp_wf.iterrows():
                        d_val = float(rw["_Delta"])
                        nxt_wf = acum_wf + d_val
                        fec_lbl = pd.to_datetime(str(rw["Fecha"]), errors="coerce")
                        lbl_wf = fec_lbl.strftime("%d/%m") if pd.notna(fec_lbl) else str(rw["Fecha"])
                        filas_wf.append({
                            "Paso": lbl_wf,
                            "Inicio": acum_wf,
                            "Fin": nxt_wf,
                            "Delta": d_val,
                            "Tipo": "Aumento" if d_val > 0 else "Disminución"
                        })
                        acum_wf = nxt_wf
                    filas_wf.append({
                        "Paso": "PIM Actual",
                        "Inicio": 0.0,
                        "Fin": acum_wf,
                        "Delta": acum_wf,
                        "Tipo": "Base / Cierre"
                    })

                    df_wf = pd.DataFrame(filas_wf)
                    df_wf["Etiqueta"] = df_wf.apply(
                        lambda r: f"{r['Delta']:+,.0f}" if r["Tipo"] != "Base / Cierre" else f"{r['Fin']:,.0f}",
                        axis=1
                    )
                    df_wf["Y_Texto"] = df_wf[["Inicio", "Fin"]].max(axis=1)
                    orden_wf = df_wf["Paso"].tolist()
                    escala_wf = alt.Scale(
                        domain=["Base / Cierre", "Aumento", "Disminución"],
                        range=["#3B82F6", "#10B981", "#EF4444"]
                    )
                    dominio_y = [
                        min(0.0, float(df_wf[["Inicio", "Fin"]].min().min())),
                        float(df_wf[["Inicio", "Fin"]].max().max()) * 1.06
                    ]
                    if pim_ini_wf > 0:
                        min_mov = float(df_wf.loc[df_wf["Tipo"] != "Base / Cierre", ["Inicio", "Fin"]].min().min())
                        max_mov = float(df_wf.loc[df_wf["Tipo"] != "Base / Cierre", ["Inicio", "Fin"]].max().max())
                        pad_y = max((max_mov - min_mov) * 0.25, 2500.0)
                        df_wf.loc[df_wf["Tipo"] == "Base / Cierre", "Inicio"] = min_mov - pad_y
                        dominio_y = [min_mov - pad_y, max_mov + pad_y]

                    st.caption("Evolución del PIM en cascada (aumentos en verde, disminuciones en rojo por fecha):")
                    barras_wf = alt.Chart(df_wf).mark_bar(cornerRadius=4, size=34).encode(
                        x=alt.X("Paso:N", sort=orden_wf, title=None, axis=alt.Axis(labelAngle=-35, labelOverlap=False)),
                        y=alt.Y("Inicio:Q", title="PIM (S/)", scale=alt.Scale(domain=dominio_y, clamp=True)),
                        y2="Fin:Q",
                        color=alt.Color("Tipo:N", scale=escala_wf, legend=alt.Legend(title=None, orient="top")),
                        tooltip=[
                            alt.Tooltip("Paso:N", title="Fecha / Hito"),
                            alt.Tooltip("Tipo:N", title="Movimiento"),
                            alt.Tooltip("Delta:Q", title="Variación S/", format="+,.2f"),
                            alt.Tooltip("Fin:Q", title="PIM resultante S/", format=",.2f")
                        ]
                    )
                    textos_wf = alt.Chart(df_wf).mark_text(dy=-8, fontSize=10, fontWeight="bold").encode(
                        x=alt.X("Paso:N", sort=orden_wf),
                        y=alt.Y("Y_Texto:Q"),
                        text="Etiqueta:N",
                        color=alt.Color("Tipo:N", scale=escala_wf, legend=None)
                    )
                    st.altair_chart((barras_wf + textos_wf).properties(height=270), use_container_width=True)

                if not df_fifo_pim.empty:
                    st.caption("Estado FIFO de cada retiro (los retornos y devoluciones pendientes cubren primero los retiros más antiguos, incluso en otras específicas):")
                    styler_fifo = (
                        df_fifo_pim.style
                        .format({
                            "Retiro Original": "{:,.2f}",
                            "Cubierto (FIFO)": "{:,.2f}",
                            "Saldo Pendiente": "{:,.2f}"
                        })
                        .set_table_styles([
                            {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.80rem")]},
                            {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "7px 9px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap")]},
                            {"selector": "th:nth-child(n+7), td:nth-child(n+7)", "props": [("text-align", "right !important"), ("white-space", "nowrap"), ("font-weight", "600")]},
                            {"selector": "td", "props": [("padding", "6px 9px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)")]}
                        ])
                    )
                    st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18); margin-bottom: 10px;'>{styler_fifo.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)

                styler_deuda = (
                    df_cc_pim.style
                    .format({
                        "Retiro (Deuda +)": lambda v: "" if abs(v) < 0.005 else f"{v:,.2f}",
                        "Abono (-Deuda)": lambda v: "" if abs(v) < 0.005 else f"{v:,.2f}",
                        "Deuda Acumulada": "{:,.2f}"
                    })
                    .set_table_styles([
                        {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.80rem")]},
                        {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "7px 9px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap")]},
                        {"selector": "th:nth-child(n+7), td:nth-child(n+7)", "props": [("text-align", "right !important"), ("white-space", "nowrap"), ("font-weight", "600")]},
                        {"selector": "td", "props": [("padding", "6px 9px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)")]}
                    ])
                )
                st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_deuda.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)


        
        if tab_config_mef is not None:
            clave_correcta = str(st.secrets.get("admin_pass", "")).strip()
            if clave_correcta and not st.session_state.get("config_autorizado", False):
                st.info("🔒 Sección confidencial: contiene controles de sincronización, telemetría y auditoría de accesos.")
                c_pwd, c_ent, _ = st.columns([1.4, 0.7, 2.0])
                with c_pwd:
                    pwd_ing = st.text_input("Clave de administrador", type="password", key="input_pwd_cfg", label_visibility="collapsed", placeholder="Ingresa clave de administrador...")
                with c_ent:
                    if st.button("🔓 Desbloquear", type="primary", use_container_width=True, key="btn_unlock_cfg"):
                        if clave_correcta and pwd_ing == clave_correcta:
                            st.session_state["config_autorizado"] = True
                            st.rerun()
                        else:
                            st.error("Clave incorrecta.")
            else:
                if clave_correcta:
                    c_btn_mef, c_lock_mef, c_info_mef = st.columns([1.15, 0.75, 2.1])
                else:
                    c_btn_mef, c_info_mef = st.columns([1.15, 2.85])
                    c_lock_mef = None
    
                with c_btn_mef:
                    if st.button("🚀 Actualizar Todo MEF", type="primary", use_container_width=True, key="btn_run_mef_cfg"):
                        with st.spinner("Consultando las 24 combinaciones en Consulta Amigable (MEF) y actualizando Google Sheets..."):
                            ok_m, msg_m = ejecutar_actualizacion_mef_completa()
                            if ok_m:
                                registrar_evento_forense("Ejecutó Actualizar Todo MEF")
                                st.cache_data.clear()
                                st.session_state.pop("fecha_sel", None)
                                st.success(msg_m)
                                st.rerun()
                            else:
                                st.error(msg_m)
                if c_lock_mef:
                    with c_lock_mef:
                        if st.button("🔒 Bloquear", use_container_width=True, key="btn_lock_cfg"):
                            st.session_state["config_autorizado"] = False
                            st.rerun()
                with c_info_mef:
                    st.caption("Extracción en paralelo desde Consulta Amigable (MEF) y telemetría en `Config_Ejecuciones`.")
    
    
                @st.cache_data(ttl=300)
                def leer_telemetria_mef():
                    wb_t = conectar_gsheets()
                    try:
                        regs_t = wb_t.worksheet("Config_Ejecuciones").get_all_records(value_render_option="UNFORMATTED_VALUE")
                        return pd.DataFrame(regs_t) if regs_t else pd.DataFrame()
                    except Exception:
                        return pd.DataFrame()
    
                df_tel = leer_telemetria_mef()
                if df_tel.empty or "Tiempo (s)" not in df_tel.columns:
                    st.info("Aún no hay ejecuciones registradas en la nube. Presiona **🚀 Actualizar Todo MEF** para iniciar la bitácora.")
                else:
                    df_tel["Tiempo (s)"] = pd.to_numeric(df_tel["Tiempo (s)"], errors="coerce").dropna()
                    s_t = df_tel["Tiempo (s)"]
                    cant_ej = int(len(s_t))
                    t_prom = float(s_t.mean()) if cant_ej > 0 else 0.0
                    t_ult = float(s_t.iloc[-1]) if cant_ej > 0 else 0.0
                    t_min = float(s_t.min()) if cant_ej > 0 else 0.0
                    t_max = float(s_t.max()) if cant_ej > 0 else 0.0
                    t_std = float(s_t.std(ddof=1)) if cant_ej > 1 else 0.0
                    t_cv = (t_std / t_prom * 100.0) if t_prom > 0 else 0.0
    
                    st.markdown(f"""
                    <div style="display: flex; flex-wrap: wrap; gap: 10px; margin: 8px 0 12px 0; align-items: stretch;">
                        <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #3B82F6; border-radius: 16px; padding: 12px 14px; box-shadow: 0 4px 12px rgba(0,0,0,0.04);">
                            <div style="font-size: 0.80rem; opacity: 0.8; margin-bottom: 4px; white-space: nowrap;">TiempoPromedio</div>
                            <div style="font-size: 1.25rem; font-weight: 800; white-space: nowrap;">{t_prom:.4f} s</div>
                        </div>
                        <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #3B82F6; border-radius: 16px; padding: 12px 14px; box-shadow: 0 4px 12px rgba(0,0,0,0.04);">
                            <div style="font-size: 0.80rem; opacity: 0.8; margin-bottom: 4px; white-space: nowrap;">CantidadEjecuciones</div>
                            <div style="font-size: 1.25rem; font-weight: 800; white-space: nowrap;">{cant_ej}</div>
                        </div>
                        <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #3B82F6; border-radius: 16px; padding: 12px 14px; box-shadow: 0 4px 12px rgba(0,0,0,0.04);">
                            <div style="font-size: 0.80rem; opacity: 0.8; margin-bottom: 4px; white-space: nowrap;">UltimoTiempoReal</div>
                            <div style="font-size: 1.25rem; font-weight: 800; white-space: nowrap;">{t_ult:.4f} s</div>
                        </div>
                        <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #3B82F6; border-radius: 16px; padding: 12px 14px; box-shadow: 0 4px 12px rgba(0,0,0,0.04);">
                            <div style="font-size: 0.80rem; opacity: 0.8; margin-bottom: 4px; white-space: nowrap;">MejorTiempo</div>
                            <div style="font-size: 1.25rem; font-weight: 800; white-space: nowrap;">{t_min:.4f} s</div>
                        </div>
                        <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #3B82F6; border-radius: 16px; padding: 12px 14px; box-shadow: 0 4px 12px rgba(0,0,0,0.04);">
                            <div style="font-size: 0.80rem; opacity: 0.8; margin-bottom: 4px; white-space: nowrap;">PeorTiempo</div>
                            <div style="font-size: 1.25rem; font-weight: 800; white-space: nowrap;">{t_max:.4f} s</div>
                        </div>
                        <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #3B82F6; border-radius: 16px; padding: 12px 14px; box-shadow: 0 4px 12px rgba(0,0,0,0.04);">
                            <div style="font-size: 0.80rem; opacity: 0.8; margin-bottom: 4px; white-space: nowrap;">DesvStd</div>
                            <div style="font-size: 1.25rem; font-weight: 800; white-space: nowrap;">{t_std:.4f} s</div>
                        </div>
                        <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #3B82F6; border-radius: 16px; padding: 12px 14px; box-shadow: 0 4px 12px rgba(0,0,0,0.04);">
                            <div style="font-size: 0.80rem; opacity: 0.8; margin-bottom: 4px; white-space: nowrap;">CV%</div>
                            <div style="font-size: 1.25rem; font-weight: 800; white-space: nowrap;">{t_cv:.3f}%</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
    
    
                    df_tel_show = df_tel.iloc[::-1].reset_index(drop=True)
                    styler_tel = (
                        df_tel_show.style
                        .format({"Tiempo (s)": "{:.6f}"})
                        .set_table_styles([
                            {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.82rem")]},
                            {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "8px 10px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("text-align", "left !important")]},
                            {"selector": "td", "props": [("padding", "6px 10px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)")]}
                        ])
                    )
                    st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18); margin-top: 8px;'>{styler_tel.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)
    
                st.markdown("---")
    
                def leer_visitas_ip():
                    wb_v = conectar_gsheets()
                    try:
                        vals = wb_v.worksheet("Visitas_IP").get_all_values(value_render_option="UNFORMATTED_VALUE")
                        if len(vals) <= 1:
                            return pd.DataFrame()
                        cols_9 = ["N°", "Fecha y Hora (Lima)", "IP Pública", "Ubicación / ISP", "Dispositivo", "Sistema Operativo", "Navegador", "Duración", "Actividad / Recorrido"]
                        def _fmt_celda_dur(val):
                            if isinstance(val, (int, float)) and val > 0:
                                tot_s = int(round(val * 1440))
                                h, rem = divmod(tot_s, 3600)
                                m, s = divmod(rem, 60)
                                return f"{h:02d}:{m:02d}:{s:02d}" if h > 0 else f"{m:02d}:{s:02d}"
                            s_v = str(val or "").strip()
                            return s_v if s_v else "—"
    
                        filas_9 = []
                        for r in vals[1:]:
                            if len(r) == 6:
                                filas_9.append([r[0], r[1], r[2], "No disponible", r[3], r[4], r[5], "—", "—"])
                            elif len(r) >= 7:
                                dur_v = _fmt_celda_dur(r[7]) if len(r) >= 8 else "—"
                                act_v = str(r[9]).strip() if len(r) >= 10 and str(r[9]).strip() else "Ingreso al Monitor"
                                filas_9.append([r[0], r[1], r[2], r[3], r[4], r[5], r[6], dur_v, act_v])
                        return pd.DataFrame(filas_9, columns=cols_9)
                    except Exception:
                        return pd.DataFrame()
    
                c_tit_ip, c_btn_ip = st.columns([3.5, 1.0])
                with c_tit_ip:
                    st.markdown("#### 🌐 Bitácora de Conexiones (IP Pública y Dispositivos)")
                with c_btn_ip:
                    if st.button("🔄 Refrescar Bitácora", key="btn_ref_ips", use_container_width=True):
                        st.rerun()
    
                df_ips = leer_visitas_ip()
                if df_ips.empty:
                    st.info("Aún no hay conexiones registradas en `Visitas_IP`. Recarga la página para capturar la primera sesión.")
                else:
                    tot_vis = len(df_ips)
                    ips_unicas = df_ips["IP Pública"].nunique() if "IP Pública" in df_ips.columns else 0
                    ult_ip = str(df_ips["IP Pública"].iloc[-1]) if "IP Pública" in df_ips.columns else "-"
                    ult_ubic = str(df_ips["Ubicación / ISP"].iloc[-1]) if "Ubicación / ISP" in df_ips.columns and str(df_ips["Ubicación / ISP"].iloc[-1]).strip() else f"{df_ips['Dispositivo'].iloc[-1]} ({df_ips['Sistema Operativo'].iloc[-1]})"
    
                    st.markdown(f"""
                    <div style="display: flex; flex-wrap: wrap; gap: 12px; margin: 8px 0 12px 0; align-items: stretch;">
                        <div style="flex: 0 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #3B82F6; border-radius: 16px; padding: 12px 16px; box-shadow: 0 4px 12px rgba(0,0,0,0.04);">
                            <div style="font-size: 0.82rem; opacity: 0.8; margin-bottom: 4px; white-space: nowrap;">Total Sesiones</div>
                            <div style="font-size: 1.3rem; font-weight: 800; white-space: nowrap;">{tot_vis:,}</div>
                        </div>
                        <div style="flex: 0 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #3B82F6; border-radius: 16px; padding: 12px 16px; box-shadow: 0 4px 12px rgba(0,0,0,0.04);">
                            <div style="font-size: 0.82rem; opacity: 0.8; margin-bottom: 4px; white-space: nowrap;">IPs Únicas</div>
                            <div style="font-size: 1.3rem; font-weight: 800; white-space: nowrap;">{ips_unicas:,}</div>
                        </div>
                        <div style="flex: 0 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #3B82F6; border-radius: 16px; padding: 12px 16px; box-shadow: 0 4px 12px rgba(0,0,0,0.04);">
                            <div style="font-size: 0.82rem; opacity: 0.8; margin-bottom: 4px; white-space: nowrap;">Última IP</div>
                            <div style="font-size: 1.3rem; font-weight: 800; white-space: nowrap;">{ult_ip}</div>
                        </div>
                        <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #3B82F6; border-radius: 16px; padding: 12px 16px; box-shadow: 0 4px 12px rgba(0,0,0,0.04);">
                            <div style="font-size: 0.82rem; opacity: 0.8; margin-bottom: 4px;">Última Ubicación / Red</div>
                            <div style="font-size: 1.3rem; font-weight: 800; white-space: normal; word-break: break-word;">{ult_ubic}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
    
    
                    df_ips_show = df_ips.iloc[::-1].reset_index(drop=True)
                    styler_ips = (
                        df_ips_show.style
                        .set_table_styles([
                            {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.82rem")]},
                            {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "8px 10px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("text-align", "left !important")]},
                            {"selector": "td", "props": [("padding", "6px 10px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)")]}
                        ])
                    )
                    st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18); margin-top: 8px;'>{styler_ips.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)

    _render_subtabs_mef()
    
    
    @st.cache_data(ttl=600)
    def generar_excel_mef_bytes(_df_c, _df_m, fec_corte, uni_opt, fue_opt, g_opt):
        df_dev_x = leer_devoluciones_pim(anio_activo)

        df_cc_x, df_fifo_x = construir_libro_deuda_pim(_df_c, fec_corte, uni_opt, fue_opt, g_opt, df_dev_x)
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            _df_c.to_excel(writer, index=False, sheet_name="Consolidado_DRE")
            _df_m.to_excel(writer, index=False, sheet_name="Mensual_DRE")
            if not df_cc_x.empty:
                df_cc_x.to_excel(writer, index=False, sheet_name="Deuda_PIM")
            if not df_fifo_x.empty:
                df_fifo_x.to_excel(writer, index=False, sheet_name="Retiros_FIFO")
        return buf.getvalue()

    st.download_button(
        label="📥 Descargar Excel DRE (.xlsx)",
        data=generar_excel_mef_bytes(df_cons, df_mens, fecha_sel, unidad_opt, fuente_opt, gen_opt),
        file_name=f"SUNASS_DRE_{fecha_sel}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
        on_click=lambda: registrar_evento_forense(f"Descargó Excel MEF ({fecha_sel})")
    )



# =====================================================================
# MÓDULO 2: SIGED & PROGRAMACIÓN DE GASTO (CRUCE INTELIGENTE)
# =====================================================================
if mod_activo == "📂 SIGED & Gasto":

    @st.cache_data(ttl=1800, show_spinner=False)
    def leer_hoja_segura(nombre, anio_sel=None):
        wb = conectar_gsheets()
        try:
            anio_ref = int(anio_sel or anio_activo)
            if nombre in ("tblMensual", "MEF_Consolidado_Unico") or anio_ref == 2026:
                ws = wb.worksheet(nombre)
            elif nombre in ("GASTO", "ANULADOS", "SIAF_PowerBI", "Devoluciones_PIM"):
                ws = asegurar_hoja_anio(wb, nombre, anio_ref)
            else:
                ws = wb.worksheet(f"{nombre}_{anio_ref}")
            regs = ws.get_all_records(value_render_option='UNFORMATTED_VALUE')
            return pd.DataFrame(regs) if regs else pd.DataFrame()
        except Exception:
            return pd.DataFrame()



    MAPA_ETAPAS_GASTO = {
        "Exp.Solicitud": "Solicitud / Requerimiento",
        "Exp.Revisión.TDR": "Revisión TDR",
        "Exp.Trámite.Presupuestal": "Trámite Presupuestal",
        "Exp.Devengado": "Devengado",
        "Exp.Dev.De.Ref.1": "Devengado (Ref. 1)",
        "Exp.Dev.De.Ref.2": "Devengado (Ref. 2)",
        "Exp.Rebaja": "Rebaja",
        "Exp.Rebaja2": "Rebaja 2",
        "Exp.Rebaja3": "Rebaja 3",
        "Exp.Rendición": "Rendición",
        "Exp.Rend.De.Ref.1": "Rendición (Ref. 1)",
        "Exp.Informe": "Informe",
        "Exp.Informe.Ref": "Informe (Ref.)"
    }
    cols_exp_gasto = list(MAPA_ETAPAS_GASTO.keys())

    def _autocompletar_exp_dev_practicantes_sheet(wb_s, df_g_in, df_ua_in):
        if df_g_in is None or df_g_in.empty or df_ua_in is None or df_ua_in.empty:
            return 0
        col_g_pr = "Genérica" if "Genérica" in df_g_in.columns else ("Generica" if "Generica" in df_g_in.columns else None)
        if not col_g_pr:
            return 0
        df_pr = df_g_in[df_g_in[col_g_pr].fillna("").astype(str).str.lower().str.contains("practic", na=False)].copy()
        if df_pr.empty:
            return 0

        as_u = df_ua_in.get("Asunto", pd.Series("", index=df_ua_in.index)).fillna("").astype(str).str.lower()
        df_orh_pl = df_ua_in[
            as_u.str.contains("practic|formativ|subvenc", na=False)
            & as_u.str.contains("planill|pago|subvenc|abono|deveng|propina|estipend", na=False)
        ].copy()
        if df_orh_pl.empty:
            return 0

        mapa_mes_pr = {
            "01": "enero", "02": "febrero", "03": "marzo", "04": "abril",
            "05": "mayo", "06": "junio", "07": "julio", "08": "agosto",
            "09": "setiembre|septiembre", "10": "octubre", "11": "noviembre", "12": "diciembre"
        }
        conectores_pr = {"de", "del", "la", "las", "el", "los", "en", "por", "para", "y", "a", "al", "correspondiente"}
        anio_def = str(datetime.now().year)
        pendientes_upd = []
        for idx_g, rp in df_pr.iterrows():
            dev_act = str(rp.get("Exp.Devengado", "")).strip().upper()
            if dev_act.startswith("202"):
                continue
            partes_m = str(rp.get("Mes.Devengue", "")).split("/")
            raw_m = partes_m[0].strip()
            if raw_m.endswith(".0"):
                raw_m = raw_m[:-2]
            mm = raw_m.zfill(2) if raw_m.isdigit() else ""
            anio_fila = partes_m[1].strip()[:4] if (len(partes_m) > 1 and partes_m[1].strip()[:4].isdigit()) else anio_def
            if not mm and "Fecha.Devengue" in rp:
                f_raw = rp.get("Fecha.Devengue", "")
                dt_p = (
                    pd.to_datetime(f_raw, unit="D", origin="1899-12-30", errors="coerce")
                    if isinstance(f_raw, (int, float)) and f_raw > 20000
                    else pd.to_datetime(str(f_raw).strip(), dayfirst=True, errors="coerce")
                )
                if pd.notna(dt_p):
                    mm = f"{dt_p.month:02d}"
                    anio_fila = str(dt_p.year)
            pat_mes = mapa_mes_pr.get(mm, "")
            meses_ok_set = set(pat_mes.split("|")) if pat_mes else set()
            apellidos_p = [w.lower() for w in str(rp.get("Persona", "")).split() if len(w) > 3]

            cands = []
            for _, ro in df_orh_pl.iterrows():
                cod_o = str(ro.get("Número de registro", "")).strip().upper()
                asu_o = str(ro.get("Asunto", "")).lower()
                ok_mes = bool(pat_mes and re.search(pat_mes, asu_o))
                ok_nom = (len(apellidos_p) >= 2 and sum(1 for a in apellidos_p if a in asu_o) >= 2)
                if ok_nom or (ok_mes and "planill" in asu_o):
                    tokens_sig = [t for t in re.findall(r"[a-záéíóúüñ0-9]+", asu_o) if t not in conectores_pr]
                    extras = [
                        t for t in tokens_sig
                        if not t.startswith("planill")
                        and not t.startswith("practic")
                        and t not in meses_ok_set
                        and t != anio_fila
                    ]
                    tiene_4_nucleo = (
                        ("planill" in asu_o)
                        and ("practic" in asu_o)
                        and ok_mes
                        and (anio_fila in asu_o)
                    )
                    tier = 0 if tiene_4_nucleo else 1
                    cands.append((tier, len(extras), cod_o))

            cands.sort(key=lambda x: (x[0], x[1], x[2]))
            unicos = list(dict.fromkeys(cod for _, _, cod in cands if cod.startswith("202")))
            if 1 <= len(unicos) <= 3:
                pendientes_upd.append((int(idx_g) + 2, unicos))

        if not pendientes_upd:
            return 0

        ws_g = asegurar_hoja_anio(wb_s, "GASTO", anio_activo)
        headers_g = ws_g.row_values(1)
        cols_dest = ["Exp.Devengado", "Exp.Dev.De.Ref.1", "Exp.Dev.De.Ref.2"]
        if "Exp.Devengado" not in headers_g:
            return 0

        info_cols = []
        for c_nom in cols_dest:
            if c_nom in headers_g:
                c_idx = headers_g.index(c_nom) + 1
                c_let = gspread.utils.rowcol_to_a1(1, c_idx).rstrip("1")
                f_col = ws_g.col_values(c_idx, value_render_option="FORMULA")
                info_cols.append((c_let, f_col))
            else:
                info_cols.append((None, []))

        lote_upd = []
        filas_tocadas = 0
        for fila_num, lista_cods in pendientes_upd:
            hubo_en_fila = False
            for pos_c, cod_val in enumerate(lista_cods[:3]):
                c_let, f_col = info_cols[pos_c]
                if not c_let:
                    continue
                val_actual_f = str(f_col[fila_num - 1]).strip() if fila_num - 1 < len(f_col) else ""
                if val_actual_f.startswith("=") or val_actual_f.upper().startswith("202"):
                    continue
                lote_upd.append({"range": f"{c_let}{fila_num}", "values": [[cod_val]]})
                hubo_en_fila = True
            if hubo_en_fila:
                filas_tocadas += 1

        if lote_upd:
            ws_g.batch_update(lote_upd, value_input_option="RAW")
        return filas_tocadas


    def _sincronizar_siged_api_ahora():
        t0_s = time.perf_counter()
        df_g_tmp = leer_hoja_segura("GASTO")
        exps_set_tmp = set()
        if not df_g_tmp.empty:
            for col in cols_exp_gasto:
                if col in df_g_tmp.columns:
                    vals = df_g_tmp[col].dropna().astype(str).str.strip().str.upper()
                    exps_set_tmp.update(v for v in vals if v.startswith("202"))
        anio_act = int(anio_activo)
        df_ns, df_nu, _, errs_s = descargar_siged_completo_desde_api(anio_act, exps_set_tmp)
        if not df_ns.empty:
            wb_s = conectar_gsheets()
            guardar_dataframe_en_sheet(wb_s, hoja_por_anio("SIGED_Consolidado"), df_ns)
            guardar_dataframe_en_sheet(wb_s, hoja_por_anio("UA_Vuelos"), df_nu)
            n_auto_pr = _autocompletar_exp_dev_practicantes_sheet(wb_s, df_g_tmp, df_nu)
            if n_auto_pr > 0:
                errs_s.append(f"Auto-completados {n_auto_pr} Exp.Devengado de practicantes en GASTO")
            dur_s = time.perf_counter() - t0_s
            registrar_ejecucion_telemetria(wb_s, "Sync Manual SIGED", dur_s, len(df_ns))
            return True, len(df_ns), len(df_nu), errs_s
        return False, 0, 0, errs_s



    c_api, c_up = st.columns([1.3, 1.7])
    with c_api:
        if st.button("🔄 Sincronizar SIGED Ahora (Forzar)", type="primary", use_container_width=True):
            with st.spinner("Sincronizando expedientes SIGED (DRE, SDEM, SRT y rastreo UA)..."):
                st.cache_data.clear()
                ok_f, n_fs, n_fu, errs_f = _sincronizar_siged_api_ahora()
                if ok_f:
                    registrar_evento_forense("Forzó Sync SIGED")
                    st.session_state.pop("f_fec_o", None)
                    st.success(f"¡Listo! {n_fs:,} expedientes SIGED y {n_fu:,} rastreos UA sincronizados.")
                    if errs_f:
                        st.caption("Avisos: " + " | ".join(errs_f))
                    st.rerun()
                else:
                    st.error("La API de SUNASS no respondió ahora. Usa el cargador manual a la derecha.")

    with c_up:
        archivos_xls = st.file_uploader(
            "Respaldo manual (.xls / .xlsx de SIGED)",
            type=["xls", "xlsx"],
            accept_multiple_files=True,
            label_visibility="collapsed"
        )
        if archivos_xls:
            lotes_manual = []
            for f in archivos_xls:
                df_p = leer_archivo_siged_universal(f.read())
                if not df_p.empty and "Número de registro" in df_p.columns:
                    df_p["Tipo"] = "Manual"
                    df_p["Área"] = "DRE"
                    lotes_manual.append(df_p)
            if lotes_manual:
                df_m_siged = pd.concat(lotes_manual, ignore_index=True).drop_duplicates(subset=["Número de registro"])
                clasif = df_m_siged.apply(clasificar_tipo_gestion, axis=1)
                df_m_siged["COLUMNA AUXILIAR"] = "1"
                df_m_siged["TIPO_GESTION"] = [c[0] for c in clasif]
                df_m_siged["SUBTIPO_TÉCNICO"] = [c[1] for c in clasif]
                wb = conectar_gsheets()
                guardar_dataframe_en_sheet(wb, hoja_por_anio("SIGED_Consolidado"), df_m_siged)
                st.cache_data.clear()
                st.success(f"¡Cargados {len(df_m_siged)} expedientes desde archivo!")
                st.rerun()

    @st.cache_data(ttl=1800)
    def obtener_bandejas_siged_cacheadas(anio_sel):
        df_siged_loc = leer_hoja_segura("SIGED_Consolidado", anio_sel)
        df_ua_loc = leer_hoja_segura("UA_Vuelos", anio_sel)
        df_gasto_loc = leer_hoja_segura("GASTO", anio_sel)
        df_anulados_loc = leer_hoja_segura("ANULADOS", anio_sel)


        if df_siged_loc.empty:
            return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

        def parsear_fec_loc(serie):
            return serie.apply(
                lambda x: pd.to_datetime(x, unit="D", origin="1899-12-30")
                if isinstance(x, (int, float)) and x > 20000
                else pd.to_datetime(str(x).strip(), dayfirst=True, errors="coerce")
            )

        df_siged_loc["Número de registro"] = df_siged_loc["Número de registro"].astype(str).str.strip().str.upper()
        df_siged_loc["TIPO_GESTION"] = df_siged_loc["TIPO_GESTION"].fillna("").astype(str).str.strip()
        df_siged_loc.loc[df_siged_loc["TIPO_GESTION"].isin(["", "0", "nan", "None"]), "TIPO_GESTION"] = "81. TÉCNICO RESIDUAL"
        df_siged_loc["Fecha_Creacion_DT"] = parsear_fec_loc(df_siged_loc["Fecha de creación"])

        # Reclasificar como 04. ENTREGABLE si el Administrado está en GASTO fuera de (vuelos, viáticos, locación, peruano, practicantes)
        if not df_gasto_loc.empty and "Persona" in df_gasto_loc.columns and "Administrado" in df_siged_loc.columns:
            import unicodedata
            def _norm_nom(s):
                s_clean = re.sub(r"\([^)]*\)", "", str(s or "")).lower()
                s_clean = "".join(c for c in unicodedata.normalize("NFD", s_clean) if unicodedata.category(c) != "Mn")
                return " ".join(re.findall(r"[a-zñ0-9]+", s_clean))

            col_g_check = "Genérica" if "Genérica" in df_gasto_loc.columns else ("Generica" if "Generica" in df_gasto_loc.columns else None)
            if col_g_check:
                s_g_low = df_gasto_loc[col_g_check].fillna("").astype(str).str.lower()
                # Excluir únicamente los 5 rubros que ya tienen captura propia; todo lo demás (talleres, consultoría, nuevos rubros) queda activo
                df_g_serv = df_gasto_loc[~s_g_low.str.contains("vuelo|viat|viát|locac|locación|peruano|practic", na=False)].copy()
            else:
                df_g_serv = df_gasto_loc.copy()

            personas_gasto_norm = []
            for p_raw in df_g_serv["Persona"].dropna().unique():
                p_n = _norm_nom(p_raw)
                tokens = [t for t in p_n.split() if len(t) >= 3 and t not in {"sac", "srl", "eirl", "sa", "del", "las", "los", "para", "servicios", "generales"}]
                if len(tokens) >= 2 and not any(k in p_n for k in ["sunat", "sedapal", "aerolinea", "latam", "sky"]):
                    personas_gasto_norm.append((str(p_raw).strip(), set(tokens)))

            if personas_gasto_norm:
                def _match_admin_gasto(adm_val):
                    a_n = _norm_nom(adm_val)
                    if not a_n:
                        return ""
                    a_tokens = set(t for t in a_n.split() if len(t) >= 3 and t not in {"sac", "srl", "eirl", "sa", "del", "las", "los", "para", "servicios", "generales"})
                    if len(a_tokens) < 2:
                        return ""
                    for nom_orig, p_tokens in personas_gasto_norm:
                        comunes = a_tokens & p_tokens
                        if len(comunes) >= min(3, len(p_tokens)) or (len(comunes) >= 2 and len(a_tokens) >= 2 and len(p_tokens) <= 3):
                            return nom_orig
                    return ""

                df_siged_loc["_Persona_Match_GASTO"] = df_siged_loc["Administrado"].apply(_match_admin_gasto)
                mask_reclasif_ent = (
                    (df_siged_loc["_Persona_Match_GASTO"] != "") &
                    (df_siged_loc["TIPO_GESTION"] == "81. TÉCNICO RESIDUAL")
                )
                df_siged_loc.loc[mask_reclasif_ent, "TIPO_GESTION"] = "04. ENTREGABLE"

        
        mapa_siged = df_siged_loc.set_index("Número de registro").to_dict(orient="index")
        mapa_ua_loc = {}
        if not df_ua_loc.empty and "Número de registro" in df_ua_loc.columns:
            df_ua_loc["Número de registro"] = df_ua_loc["Número de registro"].astype(str).str.strip().str.upper()
            for _, rua in df_ua_loc.iterrows():
                d_ua = rua.to_dict()
                mapa_ua_loc[d_ua["Número de registro"]] = d_ua

        # Índice inverso de expedientes imputados en GASTO
        exps_g_set = set()
        indice_imputados = {}


        COLS_CLAVE_DEV = ["Exp.Devengado", "Exp.Dev.De.Ref.1", "Exp.Dev.De.Ref.2"]
        COLS_SOL_RESPALDO = ["Exp.Solicitud", "Exp.Revisión.TDR", "Exp.Trámite.Presupuestal"]
        COLS_CLAVE_REND = ["Exp.Rendición", "Exp.Rend.De.Ref.1"]

        def num_gasto(fila_g, col_m):
            val = pd.to_numeric(fila_g.get(col_m, 0), errors="coerce")
            return 0.0 if pd.isna(val) else float(val)

        def _fmt_f_gasto(v_raw):
            if isinstance(v_raw, (int, float)) and v_raw > 20000:
                return pd.to_datetime(v_raw, unit="D", origin="1899-12-30").strftime("%d/%m/%Y")
            dt_v = pd.to_datetime(str(v_raw or "").strip(), dayfirst=True, errors="coerce")
            return dt_v.strftime("%d/%m/%Y") if pd.notna(dt_v) else ""

        exps_g_set = set()
        indice_imputados = {}

        if not df_gasto_loc.empty:
            cols_presentes = [c for c in cols_exp_gasto if c in df_gasto_loc.columns]
            for idx_g, rg in df_gasto_loc.iterrows():
                exps_en_fila = []
                for col in cols_presentes:
                    val = str(rg.get(col, "")).strip().upper()
                    if val.startswith("202"):
                        etapa_nom = MAPA_ETAPAS_GASTO[col]
                        exps_en_fila.append((col, val, etapa_nom))
                        exps_g_set.add(val)

                if not exps_en_fila:
                    continue

                # 1. SIGED Clave de Devengue: Exp.Devengado (o Ref), y si no existe -> Exp.Solicitud/TDR/Presup
                col_clave_dev = next((c for c in COLS_CLAVE_DEV if any(c == col for col, _, _ in exps_en_fila)), None)
                if not col_clave_dev:
                    col_clave_dev = next((c for c in COLS_SOL_RESPALDO if any(c == col for col, _, _ in exps_en_fila)), None)

                # 2. SIGED Clave de Rendición: Exp.Rendición (o Ref), y si no existe -> Exp.Devengado
                col_clave_rend = next((c for c in COLS_CLAVE_REND if any(c == col for col, _, _ in exps_en_fila)), None)
                if not col_clave_rend:
                    col_clave_rend = next((c for c in COLS_CLAVE_DEV if any(c == col for col, _, _ in exps_en_fila)), None)

                # Columnas resumen de Devengue en GASTO
                est_dev_res = str(rg.get("GASTO", "")).strip()
                fec_dev_res = _fmt_f_gasto(rg.get("Fecha.Devengue", ""))
                imp_dev_res = num_gasto(rg, "Importe.Devengue")
                if abs(imp_dev_res) <= 0.001:
                    imp_dev_res = num_gasto(rg, "Monto.Dev.") + num_gasto(rg, "Monto.Por.Devengar")
                m_usd = num_gasto(rg, "Monto.USD")

                # Columnas resumen de Rendición en GASTO
                est_rend_res = str(rg.get("RENDICIÓN", "")).strip()
                fec_proc_res = _fmt_f_gasto(rg.get("Fecha.Proceso", ""))
                imp_rend_res = num_gasto(rg, "Importe.Rendición")
                tiene_rend_activa = (
                    abs(imp_rend_res) > 0.001 or
                    any(k in est_rend_res.upper() for k in ["PAGAD", "POR PAGAR", "PENDIENTE"])
                )

                siaf_val = str(rg.get("SIAF", "")).strip()
                if siaf_val.endswith(".0"):
                    siaf_val = siaf_val[:-2]
                os_val = str(rg.get("OS", "")).strip()
                pers_val = str(rg.get("Persona", "")).strip()
                gen_val = str(rg.get("Genérica", "")).strip()
                detalle_val = str(rg.get("Detalle", rg.get("Concepto", rg.get("Descripción", "")))).strip()

                for col_act, exp_act, etapa_act in exps_en_fila:
                    otros_fila = list(dict.fromkeys([
                        f"{e} ({et})" for _, e, et in exps_en_fila
                        if not (e == exp_act and et == etapa_act)
                    ]))

                    es_clave_dev = (col_act == col_clave_dev)
                    es_clave_rend = (col_act == col_clave_rend) and tiene_rend_activa

                    # Armar etiqueta de Estado con Fecha Real o Proyectada según corresponda
                    partes_est_f = []
                    if es_clave_dev and est_dev_res:
                        if "POR DEVENGAR" in est_dev_res.upper():
                            partes_est_f.append(f"{est_dev_res} (proy. {fec_dev_res})" if fec_dev_res else est_dev_res)
                        else:
                            partes_est_f.append(f"{est_dev_res} ({fec_dev_res})" if fec_dev_res else est_dev_res)
                    if es_clave_rend and est_rend_res:
                        if "POR PAGAR" in est_rend_res.upper() or "PENDIENTE" in est_rend_res.upper():
                            partes_est_f.append(f"{est_rend_res} (proy. {fec_proc_res})" if fec_proc_res else est_rend_res)
                        else:
                            partes_est_f.append(f"{est_rend_res} ({fec_proc_res})" if fec_proc_res else est_rend_res)
                    if not partes_est_f and est_dev_res:
                        partes_est_f.append(f"{est_dev_res} ({fec_dev_res})" if fec_dev_res else est_dev_res)

                    indice_imputados.setdefault(exp_act, []).append({
                        "Etapa": etapa_act,
                        "Imp_Dev_PEN": imp_dev_res if es_clave_dev else 0.0,
                        "Imp_Rend_PEN": imp_rend_res if es_clave_rend else 0.0,
                        "Dev_USD": m_usd if es_clave_dev else 0.0,
                        "Es_Clave_Dev": es_clave_dev,
                        "Es_Clave_Rend": es_clave_rend,
                        "SIAF": siaf_val,
                        "OS": os_val,
                        "Persona": pers_val,
                        "Genérica": gen_val,
                        "Estado_GASTO": " | ".join(dict.fromkeys(partes_est_f)),
                        "Detalle_GASTO": detalle_val,
                        "Relacionados": " | ".join(otros_fila) if otros_fila else "Único en fila"
                    })

        filas_imp = []
        for exp_cod, regs_g in indice_imputados.items():
            info_s = mapa_siged.get(exp_cod) or mapa_ua_loc.get(exp_cod) or {}
            etapas_unicas = " / ".join(dict.fromkeys(r["Etapa"] for r in regs_g))
            siafs_unicos = ", ".join(dict.fromkeys(r["SIAF"] for r in regs_g if r["SIAF"]))
            os_unicos = ", ".join(dict.fromkeys(r["OS"] for r in regs_g if r["OS"]))
            personas_unicas = " / ".join(dict.fromkeys(r["Persona"] for r in regs_g if r["Persona"]))
            genericas_unicas = " / ".join(dict.fromkeys(r["Genérica"] for r in regs_g if r["Genérica"]))
            estados_unicos = " / ".join(dict.fromkeys(r["Estado_GASTO"] for r in regs_g if r["Estado_GASTO"]))
            rels_unicos = " ; ".join(dict.fromkeys(r["Relacionados"] for r in regs_g if r["Relacionados"] != "Único en fila"))
            detalles_g = " | ".join(dict.fromkeys(r["Detalle_GASTO"] for r in regs_g if r["Detalle_GASTO"]))

            tot_imp_dev = sum(r["Imp_Dev_PEN"] for r in regs_g)
            tot_imp_rend = sum(r["Imp_Rend_PEN"] for r in regs_g)
            tot_usd = sum(r["Dev_USD"] for r in regs_g)
            tiene_rend_clave = any(r.get("Es_Clave_Rend") for r in regs_g)

            partes_imp = []
            if abs(tot_imp_dev) > 0.001:
                partes_imp.append(f"Devengue: S/ {tot_imp_dev:,.2f}")
            if abs(tot_imp_rend) > 0.001 or tiene_rend_clave:
                partes_imp.append(f"Rendición: S/ {tot_imp_rend:,.2f}")
            if abs(tot_usd) > 0.001:
                partes_imp.append(f"USD {tot_usd:,.2f}")
            importe_clave_txt = " | ".join(partes_imp)

            filas_imp.append({
                "Número de registro": exp_cod,
                "Fecha de creación": info_s.get("Fecha de creación", ""),
                "Área": info_s.get("Área", "UA/GASTO" if exp_cod in mapa_ua_loc else "GASTO"),
                "TIPO_GESTION": info_s.get("TIPO_GESTION", "IMPUTADO EN GASTO"),
                "Etapa_GASTO": etapas_unicas,
                "💰 Importe Clave": importe_clave_txt,
                "SIAF": siafs_unicos,
                "OS": os_unicos,
                "Persona_GASTO": personas_unicas,
                "Genérica_GASTO": genericas_unicas,
                "Estado_GASTO": estados_unicos,
                "Asunto": info_s.get("Asunto", detalles_g if detalles_g else "(Registrado directamente en GASTO)"),
                "Observación": info_s.get("Observación", ""),
                "Ubicación Área": info_s.get("Ubicación Área", ""),
                "Ubicación Persona": info_s.get("Ubicación Persona", ""),
                "Expedientes_Relacionados": rels_unicos if rels_unicos else "Sin otros expedientes en fila"
            })


        

        df_imputados_loc = pd.DataFrame(filas_imp)
        if not df_imputados_loc.empty:
            df_imputados_loc["Fecha_Creacion_DT"] = parsear_fec_loc(df_imputados_loc["Fecha de creación"])

        exps_anul_set = set()
        if not df_anulados_loc.empty:
            col_anul = df_anulados_loc.columns[0]
            vals_a = df_anulados_loc[col_anul].dropna().astype(str).str.strip().str.upper()
            exps_anul_set.update(v for v in vals_a if v.startswith("202"))

        exps_usados_loc = set(exps_g_set) | exps_anul_set

        df_pend_loc = df_siged_loc[~df_siged_loc["Número de registro"].isin(exps_usados_loc)].copy()

        solicitudes_sin_dev = set()
        if not df_gasto_loc.empty and "Exp.Solicitud" in df_gasto_loc.columns and "Exp.Devengado" in df_gasto_loc.columns:
            for _, rg in df_gasto_loc.iterrows():
                sol = str(rg.get("Exp.Solicitud", "")).strip().upper()
                dev = str(rg.get("Exp.Devengado", "")).strip().upper()
                if sol.startswith("202") and not dev.startswith("202"):
                    solicitudes_sin_dev.add(sol)

        filas_oc = []
        if "Observación" in df_siged_loc.columns:
            exps_ya_pend = set(df_pend_loc["Número de registro"])
            for _, r_orig in df_siged_loc.iterrows():
                exp_orig = str(r_orig.get("Número de registro", "")).strip().upper()
                obs = str(r_orig.get("Observación", ""))
                if exp_orig in solicitudes_sin_dev and obs:
                    for exp_citado in extraer_expedientes_en_texto(obs):
                        if exp_citado == exp_orig:
                            continue
                        exp_resuelto = exp_citado
                        info_ua = mapa_ua_loc.get(exp_citado, {})
                        if len(info_ua) == 0 and len(mapa_ua_loc) > 0:
                            partes = exp_citado.split("-")
                            if len(partes) == 3:
                                p_anio, p_tipo, num5 = partes
                                if len(num5) == 5:
                                    candidatos = [f"{p_anio}-{p_tipo}-{num5}{d}" for d in range(10)]
                                    candidatos.append(f"{p_anio}-{p_tipo}-0{num5}")
                                    for cand in candidatos:
                                        if cand in mapa_ua_loc and cand not in exps_usados_loc:
                                            asunto_cand = str(mapa_ua_loc[cand].get("Asunto", "")).lower()
                                            if ("electronica" in asunto_cand or "electrónica" in asunto_cand) and ("solicitud de pago" in asunto_cand or "orden de servicio" in asunto_cand):
                                                exp_resuelto = cand
                                                info_ua = mapa_ua_loc[cand]
                                                break
                        if exp_resuelto not in exps_usados_loc and exp_resuelto not in exps_ya_pend:
                            exps_ya_pend.add(exp_resuelto)
                            asunto_ua = info_ua.get("Asunto", f"Expediente generado desde observación de {exp_orig}")
                            area_ua = info_ua.get("Ubicación Área", "UA / Tesorería")
                            pers_ua = info_ua.get("Ubicación Persona", "")
                            pers_gasto = ""
                            if not df_gasto_loc.empty and "Exp.Solicitud" in df_gasto_loc.columns:
                                m_g = df_gasto_loc[df_gasto_loc["Exp.Solicitud"].astype(str).str.strip().str.upper() == exp_orig]
                                if not m_g.empty:
                                    pers_gasto = f" ({m_g.iloc[0].get('Persona', '')})"
                            nota_flex = f" [Corregido desde {exp_citado}]" if exp_resuelto != exp_citado else ""
                            filas_oc.append({
                                "Número de registro": exp_resuelto,
                                "Fecha de creación": info_ua.get("Fecha de creación", r_orig.get("Fecha de creación", "")),
                                "TIPO_GESTION": "01. PASAJES (DEVENGUE UA)",
                                "Asunto": asunto_ua,
                                "Ubicación Área": area_ua,
                                "Ubicación Persona": pers_ua,
                                "Área": "UA",
                                "Tipo": info_ua.get("Tipo", "Enviado"),
                                "Sugerencia_GASTO": f"✈️ Asociado a solicitud {exp_orig}{pers_gasto}{nota_flex} -> Registrar en Exp.Devengado (Obs: {obs[:80]})"
                            })

        def sugerir_imp_loc(row):
            asunto = str(row.get("Asunto", ""))
            tipo = str(row.get("TIPO_GESTION", ""))
            if df_gasto_loc.empty:
                return "Sin base GASTO"
            m_siaf = re.search(r"siaf[^\d]{0,8}0*(\d{2,6})", asunto, re.IGNORECASE)
            if m_siaf:
                num_siaf = m_siaf.group(1)
                if "SIAF" in df_gasto_loc.columns:
                    match = df_gasto_loc[df_gasto_loc["SIAF"].astype(str).str.strip().str.lstrip("0") == num_siaf]
                    if not match.empty:
                        r0 = match.iloc[0]
                        return f"🔗 SIAF {num_siaf} -> {r0.get('Persona', '')} | {r0.get('Genérica', '')} (Rend: {r0.get('Exp.Rendición', '')})"
                return f"🔍 SIAF {num_siaf} detectado (no hallado en GASTO)"
            if "ENTREGABLE" in tipo and "Persona" in df_gasto_loc.columns and "GASTO" in df_gasto_loc.columns:
                por_dev = df_gasto_loc[df_gasto_loc["GASTO"].astype(str).str.upper() == "POR DEVENGAR"]
                asunto_low = asunto.lower()
                for _, rg in por_dev.iterrows():
                    pers = str(rg.get("Persona", "")).strip()
                    if len(pers) > 5:
                        apellidos = [p.lower() for p in pers.split() if len(p) > 3]
                        if sum(1 for a in apellidos if a in asunto_low) >= 2:
                            return f"📄 Cuota pendiente -> {pers} ({rg.get('OS', '')} | Mes {rg.get('Mes.Devengue', '')})"
            return "🆕 Nuevo registro para GASTO"

        df_pg = df_pend_loc[df_pend_loc["TIPO_GESTION"].isin(rubros_gasto)].copy()
        if not df_pg.empty:
            df_pg["Sugerencia_GASTO"] = df_pg.apply(sugerir_imp_loc, axis=1)
        if filas_oc:
            df_oc = pd.DataFrame(filas_oc)
            if "Fecha de creación" not in df_oc.columns:
                df_oc["Fecha de creación"] = pd.Timestamp.now(tz="America/Lima").strftime("%d/%m/%Y")
            df_pg = pd.concat([df_oc, df_pg], ignore_index=True)

        if not df_pg.empty and "Fecha de creación" in df_pg.columns:
            df_pg["Fecha_Creacion_DT"] = parsear_fec_loc(df_pg["Fecha de creación"])
        else:
            df_pg["Fecha_Creacion_DT"] = pd.NaT

        df_ot = df_siged_loc[
            (~df_siged_loc["TIPO_GESTION"].isin(rubros_gasto)) &
            (~df_siged_loc["Número de registro"].isin(exps_usados_loc))
        ].copy()
        df_ot["Fecha_Creacion_DT"] = parsear_fec_loc(df_ot["Fecha de creación"])

        return df_siged_loc, df_gasto_loc, df_pend_loc, df_pg, df_ot, df_imputados_loc

    rubros_gasto = [
        "01. PASAJES", "01. PASAJES (DEVENGUE UA)", "02. VIÁTICOS", "02. VIÁTICOS PAGADOS",
        "03. RENDICIONES", "03. RENDICIONES PAGADAS",
        "04. ENTREGABLE", "05. CONTRATACIONES", "05. EL PERUANO"
    ]

    df_siged, df_gasto, df_pendientes, df_pend_gasto, df_otros_siged, df_imputados = obtener_bandejas_siged_cacheadas(anio_activo)
    if df_siged.empty:
        st.info("Presiona **🔄 Sincronizar SIGED (API SUNASS)** o sube los `.xls` de SIGED para comenzar.")
        st.stop()
    
    exps_gasto_set = set()
    if not df_gasto.empty:
        for col in cols_exp_gasto:
            if col in df_gasto.columns:
                vals = df_gasto[col].dropna().astype(str).str.strip().str.upper()
                exps_gasto_set.update(v for v in vals if v.startswith("202"))

    @st.cache_data(ttl=1800, show_spinner=False)
    def _cargar_mef_en_siged(nombre_hoja):
        df_m = leer_hoja_segura(nombre_hoja)
        if df_m.empty:
            return df_m
        if "Fecha" in df_m.columns:
            df_m["Fecha"] = df_m["Fecha"].apply(
                lambda x: pd.to_datetime(x, unit="D", origin="1899-12-30").strftime("%Y-%m-%d")
                if isinstance(x, (int, float)) else str(x).strip()
            )
        if "ConsultaRealizada" in df_m.columns:
            partes = df_m["ConsultaRealizada"].astype(str).str.split("|", expand=True)
            df_m["Meta"] = partes.get(0, "").astype(str).str.strip()
            df_m["Fuente"] = partes.get(1, "").astype(str).str.strip()
            df_m["Generica"] = partes.get(2, "").astype(str).str.strip()
            df_m = df_m[df_m["Meta"].isin(["1", "61"])].copy()
            df_m["Unidad"] = df_m["Meta"].apply(lambda m: "SRT" if str(m).strip() == "1" else ("SDEM" if str(m).strip() == "61" else f"Meta {m}"))
        for c_num in ["PIM", "Devengado", "Dif_PIM", "Dif_Certificacion"]:
            if c_num in df_m.columns:
                df_m[c_num] = pd.to_numeric(df_m[c_num], errors="coerce").fillna(0.0)
        return df_m

    if "df_mens" not in locals():
        df_mens = _cargar_mef_en_siged("tblMensual")
    if "df_cons" not in locals():
        df_cons = _cargar_mef_en_siged("MEF_Consolidado_Unico")



    # =================================================================
    # BUSCADOR INTELIGENTE TIPO GOOGLE (EXPEDIENTE, SIAF, OS, ASUNTO)
    # =================================================================
    def _norm_busq_txt(s):
        import unicodedata
        s_low = str(s or "").lower()
        s_sin_tilde = "".join(c for c in unicodedata.normalize("NFD", s_low) if unicodedata.category(c) != "Mn")
        return " ".join(s_sin_tilde.split())

    def buscar_universal_google(df_base, query_raw, mapa_grupos):
        """Motor universal de 4 etapas: normalización sin tildes, operadores ('\"\"', OR/O, -excluir), stopwords y ranking."""
        if df_base.empty or not (query_raw and query_raw.strip()):
            return df_base, False, ""

        q_clean = " ".join(query_raw.strip().split())
        q_norm = _norm_busq_txt(q_clean)
        stopwords = {"de", "la", "el", "los", "las", "del", "al", "por", "para", "en", "y", "a", "un", "una", "con", "su", "sus"}

        # Construir texto normalizado por grupo de campos
        textos_grupo = {}
        for etiq, cols in mapa_grupos.items():
            cols_ok = [c for c in cols if c in df_base.columns]
            if cols_ok:
                s_g = pd.Series(
                    [_norm_busq_txt(" ".join(str(x) for x in vals)) for vals in df_base[cols_ok].fillna("").values],
                    index=df_base.index
                )
                if "SIAF" in cols_ok:
                    s_g = s_g + " siaf " + df_base["SIAF"].fillna("").astype(str).apply(_norm_busq_txt)
                if "OS" in cols_ok:
                    s_g = s_g + " os " + df_base["OS"].fillna("").astype(str).apply(_norm_busq_txt)
                textos_grupo[etiq] = s_g

        if not textos_grupo:
            return df_base, False, ""

        blob_total = pd.Series("", index=df_base.index)
        for s_g in textos_grupo.values():
            blob_total = blob_total + " | " + s_g

        # 1. Extraer exclusiones (-palabra) y frases entre comillas ("...")
        exclusiones = [_norm_busq_txt(m) for m in re.findall(r"(?:^|\s)-([^\s\"']+)", q_clean)]
        q_sin_excl = re.sub(r"(?:^|\s)-[^\s\"']+", " ", q_clean).strip()
        frases_comillas = [_norm_busq_txt(m) for m in re.findall(r'"([^"]+)"', q_sin_excl) if m.strip()]
        resto_q = re.sub(r'"[^"]+"', " ", q_sin_excl).strip()

        # 2. Evaluar máscara booleana (OR / O / | vs AND implícito)
        usa_or = bool(re.search(r"(?:^|\s)(?:O|OR|\|)(?:\s|$)", resto_q))
        if usa_or:
            ramas_raw = [r.strip() for r in re.split(r"\s+(?:O|OR|\|)\s+", resto_q) if r.strip()]
            ramas_tokens = []
            for r_str in ramas_raw:
                tks = [t for t in _norm_busq_txt(r_str).split() if t not in stopwords] or _norm_busq_txt(r_str).split()
                if tks:
                    ramas_tokens.append(tks)
            mask_inc = pd.Series(False, index=df_base.index)
            for tks in ramas_tokens:
                m_r = pd.Series(True, index=df_base.index)
                for tk in tks:
                    m_r &= blob_total.str.contains(re.escape(tk), na=False)
                mask_inc |= m_r
            modo_desc = "combinación O (OR)"
        else:
            tks_and = [t for t in _norm_busq_txt(resto_q).split() if t not in stopwords]
            if not tks_and and resto_q:
                tks_and = _norm_busq_txt(resto_q).split()
            ramas_tokens = [tks_and] if tks_and else []
            mask_inc = pd.Series(True, index=df_base.index)
            for tk in tks_and:
                mask_inc &= blob_total.str.contains(re.escape(tk), na=False)
            modo_desc = "frase exacta" if (frases_comillas and not tks_and) else "búsqueda inteligente"

        for fr in frases_comillas:
            mask_inc &= blob_total.str.contains(re.escape(fr), na=False)
        for ex in exclusiones:
            if ex:
                mask_inc &= ~blob_total.str.contains(re.escape(ex), na=False)

        df_res = df_base[mask_inc].copy()
        if df_res.empty:
            return df_res, True, modo_desc

        # 3. Identificar en qué campo exacto coincidió + Puntaje de relevancia (Ranking)
        frase_objetivo = frases_comillas[0] if frases_comillas else (" ".join(ramas_tokens[0]) if ramas_tokens else q_norm)
        coincide_en = []
        scores = []

        for idx in df_res.index:
            hits = []
            sc = 0
            for etiq, s_g in textos_grupo.items():
                val_g = s_g.loc[idx]
                if not val_g.strip():
                    continue    
                ok_comillas = all(fr in val_g for fr in frases_comillas)
                ok_ramas = True if not ramas_tokens else any(all(tk in val_g for tk in tks) for tks in ramas_tokens)
                if ok_comillas and ok_ramas and (frases_comillas or ramas_tokens):
                    hits.append(etiq)
                    peso_campo = 30 if etiq in ("Expediente", "Asunto") else 10
                    sc += peso_campo
                    if frase_objetivo and frase_objetivo in val_g:
                        sc += 50  # Bonus alto si la frase aparece junta en orden exacto
            coincide_en.append(" y ".join(hits) if hits else "Cruce entre campos")
            scores.append(sc)

        df_res["_Donde"] = coincide_en
        df_res["_Score_Busq"] = scores
        df_res = df_res.sort_values(
            by=["Fecha_Creacion_DT", "_Score_Busq", "Número de registro"] if "Fecha_Creacion_DT" in df_res.columns else ["_Score_Busq", "Número de registro"],
            ascending=[False, False, False],
            na_position="last"
        ).drop(columns=["_Score_Busq"])
        return df_res, True, modo_desc

    
    def detectar_campo_coincidencia(df_res, terminos, mapa_campos):
        if df_res.empty or not terminos:
            return pd.Series("", index=df_res.index)
        hallazgos = []
        for _, fila in df_res.iterrows():
            encontrados = []
            for col, etiqueta in mapa_campos.items():
                if col in df_res.columns:
                    val_str = str(fila.get(col, "")).strip()
                    val_low = val_str.lower()
                    if any(t in val_low for t in terminos):
                        resumen_val = val_str if len(val_str) <= 65 else val_str[:62] + "..."
                        encontrados.append(f"{etiqueta}: {resumen_val}")
            hallazgos.append(" | ".join(dict.fromkeys(encontrados)) if encontrados else "Coincidencia general")
        return pd.Series(hallazgos, index=df_res.index)

    def filtrar_y_marcar_coincidencia(df_base, query_txt, mapa_campos):
        if df_base.empty or not (query_txt and query_txt.strip()):
            return df_base, False
        terms = [t.strip().lower() for t in query_txt.strip().split() if t.strip()]
        if not terms:
            return df_base, False
        cols_txt = [c for c in df_base.columns if c != "Fecha_Creacion_DT"]
        blob = pd.Series(
            [" ".join(vals) for vals in df_base[cols_txt].fillna("").astype(str).values],
            index=df_base.index
        ).str.lower()
        if "SIAF" in df_base.columns:
            blob = blob + " siaf " + df_base["SIAF"].fillna("").astype(str).str.lower()
        if "OS" in df_base.columns:
            blob = blob + " os " + df_base["OS"].fillna("").astype(str).str.lower()
        mask = pd.Series(True, index=df_base.index)
        for tk in terms:
            mask &= blob.str.contains(re.escape(tk), na=False)
        df_res = df_base[mask].copy()
        df_res["🔍 Coincidencia"] = detectar_campo_coincidencia(df_res, terms, mapa_campos)
        return df_res, True
    
    # =================================================================
    # BANNER EJECUTIVO Y 4 TARJETAS MÉTRICAS
    # =================================================================
    hoy_str = pd.Timestamp.now(tz="America/Lima").strftime("%d/%m/%Y")
    fec_otras_validas = df_otros_siged["Fecha_Creacion_DT"].dropna()
    n_hoy_gasto = int((df_pend_gasto["Fecha_Creacion_DT"].dt.strftime("%d/%m/%Y") == hoy_str).sum()) if not df_pend_gasto.empty else 0
    n_hoy_otros = int((fec_otras_validas.dt.strftime("%d/%m/%Y") == hoy_str).sum()) if not fec_otras_validas.empty else 0
    total_hoy = n_hoy_gasto + n_hoy_otros

    if total_hoy > 0:
        msg_hoy = f"<b>{total_hoy} expedientes</b> generados hoy ({hoy_str}: {n_hoy_gasto} en Gasto y {n_hoy_otros} en Explorador Diario)."
    else:
        ult_f = fec_otras_validas.max().strftime("%d/%m/%Y") if not fec_otras_validas.empty else "sin fecha"
        n_ult = int((fec_otras_validas.dt.strftime("%d/%m/%Y") == ult_f).sum()) if not fec_otras_validas.empty else 0
        msg_hoy = f"Hoy aún sin ingresos nuevos; último corte (<b>{ult_f}</b>) tuvo <b>{n_ult} expedientes</b>."

    color_b_sig = "#F59E0B" if len(df_pend_gasto) > 0 else "#10B981"
    icono_b_sig = "📋" if len(df_pend_gasto) > 0 else "🌟"
    st.markdown(f"""
    <div style="background-color: var(--secondary-background-color); border-radius: 16px; padding: 14px 16px; margin: 4px 0 12px 0; border: 1px solid rgba(128,128,128,0.15); border-left: 5px solid {color_b_sig}; box-shadow: 0 4px 12px rgba(0,0,0,0.03);">
        <div style="font-size: 0.93rem;">
            {icono_b_sig} Tienes <b>{len(df_pend_gasto)} expedientes por imputar</b> en Gasto, <b>{len(df_imputados):,} ya imputados</b> y {msg_hoy}
        </div>
    </div>
    """, unsafe_allow_html=True)

    fec_gasto_validas = df_pend_gasto["Fecha_Creacion_DT"].dropna() if not df_pend_gasto.empty else pd.Series(dtype="datetime64[ns]")
    ult_fec_g = fec_gasto_validas.max().strftime("%d/%m/%Y") if not fec_gasto_validas.empty else "sin fecha"
    n_ult_g = int((fec_gasto_validas.dt.strftime("%d/%m/%Y") == ult_fec_g).sum()) if not fec_gasto_validas.empty else 0

    ult_fec_o = fec_otras_validas.max().strftime("%d/%m/%Y") if not fec_otras_validas.empty else "sin fecha"
    n_ult_o = int((fec_otras_validas.dt.strftime("%d/%m/%Y") == ult_fec_o).sum()) if not fec_otras_validas.empty else 0
    n_filas_gasto = len(df_gasto) if not df_gasto.empty else 0

    def desglose_areas_txt(df_sub, col_area="Área"):
        if df_sub is None or df_sub.empty or col_area not in df_sub.columns:
            return "Sin registros"
        s = df_sub[col_area].fillna("").astype(str).str.strip().str.upper()
        partes = []
        for ar in ["DRE", "SDEM", "SRT", "UA"]:
            cnt = int((s == ar).sum())
            if cnt > 0:
                partes.append(f"{ar}: {cnt:,}")
        otros_cnt = int((~s.isin(["DRE", "SDEM", "SRT", "UA"])).sum())
        if otros_cnt > 0:
            partes.append(f"Otros: {otros_cnt:,}")
        return " · ".join(partes) if partes else "Sin área"

    exps_siged_set = set(df_siged["Número de registro"])

    # 1. Imputados: normalizar Área (si vino directo de GASTO sin SIGED, queda como UA)
    df_imp_areas = df_imputados.copy() if not df_imputados.empty else pd.DataFrame()
    if not df_imp_areas.empty:
        df_imp_areas["Área_Clean"] = df_imp_areas["Área"].replace({"UA/GASTO": "UA", "GASTO": "UA"}).fillna("UA")

    # 2. Anulados dentro de SIGED_Consolidado
    df_anul_hoja = leer_hoja_segura("ANULADOS")
    exps_anul_siged = set()
    if not df_anul_hoja.empty:
        col_a0 = df_anul_hoja.columns[0]
        exps_anul_siged = {
            v for v in df_anul_hoja[col_a0].dropna().astype(str).str.strip().str.upper()
            if v in exps_siged_set
        }
    df_anul_siged = df_siged[df_siged["Número de registro"].isin(exps_anul_siged)].copy()

    # 3. Universo consolidado de los 4 grupos para el desglose total
    df_tot_univ = pd.concat([
        df_imp_areas[["Número de registro", "Área_Clean"]].rename(columns={"Área_Clean": "Área"}) if not df_imp_areas.empty else pd.DataFrame(),
        df_pend_gasto[["Número de registro", "Área"]] if not df_pend_gasto.empty else pd.DataFrame(),
        df_anul_siged[["Número de registro", "Área"]] if not df_anul_siged.empty else pd.DataFrame(),
        df_otros_siged[["Número de registro", "Área"]] if not df_otros_siged.empty else pd.DataFrame()
    ], ignore_index=True)

    n_imp_dre = int(df_imp_areas["Área_Clean"].isin(["DRE", "SDEM", "SRT"]).sum()) if not df_imp_areas.empty else 0
    n_imp_ua = len(df_imputados) - n_imp_dre
    n_pg_dre = int(df_pend_gasto["Área"].isin(["DRE", "SDEM", "SRT"]).sum()) if not df_pend_gasto.empty else 0
    n_pg_ua = len(df_pend_gasto) - n_pg_dre
    tot_dre = len(df_siged)
    tot_ua = n_imp_ua + n_pg_ua

    badge_pg = (
        f"<div style='display: inline-block; margin-top: 6px; padding: 2px 9px; border-radius: 999px; font-size: 0.76rem; font-weight: 600; background-color: rgba(245, 158, 11, 0.14); color: #D97706; white-space: nowrap;'>↑ {n_pg_dre:,} DRE + {n_pg_ua:,} UA</div>"
        if len(df_pend_gasto) > 0 else
        f"<div style='display: inline-block; margin-top: 6px; padding: 2px 9px; border-radius: 999px; font-size: 0.76rem; font-weight: 600; background-color: rgba(128, 128, 128, 0.12); opacity: 0.85; white-space: nowrap;'>{n_pg_dre:,} DRE + {n_pg_ua:,} UA</div>"
    )    
    st.markdown(f"""
    <div style="display: flex; flex-wrap: wrap; gap: 10px; margin: 6px 0 14px 0; align-items: stretch;">
        <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #3B82F6; border-radius: 16px; padding: 12px 15px; box-shadow: 0 4px 12px rgba(0,0,0,0.04);">
            <div style="font-size: 0.82rem; opacity: 0.85; margin-bottom: 4px; white-space: nowrap;">📥 Total Universo</div>
            <div style="font-size: 1.35rem; font-weight: 800; white-space: nowrap;">{len(df_tot_univ):,}</div>
            <div style="display: inline-block; margin-top: 6px; padding: 2px 9px; border-radius: 999px; font-size: 0.76rem; font-weight: 600; background-color: rgba(128,128,128,0.12); opacity: 0.85; white-space: nowrap;">{tot_dre:,} DRE + {tot_ua:,} UA</div>
        </div>
        <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #10B981; border-radius: 16px; padding: 12px 15px; box-shadow: 0 4px 12px rgba(0,0,0,0.04);">
            <div style="font-size: 0.82rem; opacity: 0.85; margin-bottom: 4px; white-space: nowrap;">✅ Imputados</div>
            <div style="font-size: 1.35rem; font-weight: 800; white-space: nowrap;">{len(df_imputados):,}</div>
            <div style="display: inline-block; margin-top: 6px; padding: 2px 9px; border-radius: 999px; font-size: 0.76rem; font-weight: 600; background-color: rgba(16,185,129,0.12); color: #059669; white-space: nowrap;">{n_imp_dre:,} DRE + {n_imp_ua:,} UA</div>
        </div>
        <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #F59E0B; border-radius: 16px; padding: 12px 15px; box-shadow: 0 4px 12px rgba(0,0,0,0.04);">
            <div style="font-size: 0.82rem; opacity: 0.85; margin-bottom: 4px; white-space: nowrap;">🆕 Por Imputar</div>
            <div style="font-size: 1.35rem; font-weight: 800; white-space: nowrap;">{len(df_pend_gasto):,}</div>
            {badge_pg}
        </div>
        <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #EF4444; border-radius: 16px; padding: 12px 15px; box-shadow: 0 4px 12px rgba(0,0,0,0.04);">
            <div style="font-size: 0.82rem; opacity: 0.85; margin-bottom: 4px; white-space: nowrap;">🚫 Anulados</div>
            <div style="font-size: 1.35rem; font-weight: 800; white-space: nowrap;">{len(df_anul_siged):,}</div>
            <div style="display: inline-block; margin-top: 6px; padding: 2px 9px; border-radius: 999px; font-size: 0.76rem; font-weight: 600; background-color: rgba(239,68,68,0.12); color: #DC2626; white-space: nowrap;">En hoja ANULADOS</div>
        </div>
        <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #6366F1; border-radius: 16px; padding: 12px 15px; box-shadow: 0 4px 12px rgba(0,0,0,0.04);">
            <div style="font-size: 0.82rem; opacity: 0.85; margin-bottom: 4px; white-space: nowrap;">📅 Otros / Diario</div>
            <div style="font-size: 1.35rem; font-weight: 800; white-space: nowrap;">{len(df_otros_siged):,}</div>
            <div style="display: inline-block; margin-top: 6px; padding: 2px 9px; border-radius: 999px; font-size: 0.76rem; font-weight: 600; background-color: rgba(99,102,241,0.12); color: #4F46E5; white-space: nowrap;">Otras gestiones DRE</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


    def construir_opciones_mes(df_base):
        if df_base.empty or "Fecha_Creacion_DT" not in df_base.columns:
            return ["Todos los meses"]
        fechas_validas = df_base["Fecha_Creacion_DT"].dropna().sort_values(ascending=False)
        if fechas_validas.empty:
            return ["Todos los meses"]
        return ["Todos los meses"] + list(dict.fromkeys(fechas_validas.dt.strftime("%m/%Y")))

    def construir_opciones_dia(df_base, mes_sel):
        if df_base.empty or "Fecha_Creacion_DT" not in df_base.columns:
            return ["Todas las fechas"]
        fechas_validas = df_base["Fecha_Creacion_DT"].dropna().sort_values(ascending=False)
        if mes_sel and mes_sel != "Todos los meses":
            fechas_validas = fechas_validas[fechas_validas.dt.strftime("%m/%Y") == mes_sel]
        if fechas_validas.empty:
            return ["Todas las fechas"]
        return ["Todas las fechas"] + list(dict.fromkeys(fechas_validas.dt.strftime("%d/%m/%Y")))

    def aplicar_filtro_mes_dia(df_base, sel_mes, sel_dia):
        res = df_base
        if sel_mes and sel_mes != "Todos los meses":
            res = res[res["Fecha_Creacion_DT"].dt.strftime("%m/%Y") == sel_mes]
        if sel_dia and sel_dia != "Todas las fechas":
            res = res[res["Fecha_Creacion_DT"].dt.strftime("%d/%m/%Y") == sel_dia]
        return res

    def aplicar_filtro_origen(df_base, sel_orig):
        if sel_orig == "Todas las áreas" or not sel_orig:
            return df_base
        if " | " in sel_orig:
            ar, tp = [x.strip() for x in sel_orig.split("|", 1)]
            m = pd.Series(True, index=df_base.index)
            if "Área" in df_base.columns:
                m &= df_base["Área"].astype(str).str.strip().str.upper() == ar.upper()
            if "Tipo" in df_base.columns:
                m &= df_base["Tipo"].astype(str).str.strip().str.capitalize() == tp.capitalize()
            return df_base[m]
        if "Área" in df_base.columns:
            return df_base[df_base["Área"].astype(str).str.strip().str.upper() == sel_orig.upper()]
        return df_base

    opciones_origen = [
        "Todas las áreas",
        "DRE", "SDEM", "SRT", "UA",
        "DRE | Recibido", "DRE | Enviado",
        "SDEM | Recibido", "SDEM | Enviado",
        "SRT | Recibido", "SRT | Enviado",
        "UA | Recibido", "UA | Enviado"
    ]

    col_gen_dyn = "Genérica" if (not df_gasto.empty and "Genérica" in df_gasto.columns) else ("Generica" if (not df_gasto.empty and "Generica" in df_gasto.columns) else None)
    otras_genericas = []
    if col_gen_dyn:
        vals_gen = df_gasto[col_gen_dyn].dropna().astype(str).str.strip()
        for g_nom in sorted(vals_gen.unique()):
            g_low = g_nom.lower()
            if g_nom and g_low not in ["nan", "none", "0", ""] and not any(k in g_low for k in ["vuelo", "viat", "viát"]):
                otras_genericas.append(g_nom)

    def _icono_por_nivel(nivel):
        return {0: "⛔", 1: "🚨", 2: "⚠️", 3: "🔵", 4: "✅"}.get(nivel, "✅")

    def _filtrar_por_imputar_por_rubro(nombre_rubro):
        if df_pend_gasto is None or df_pend_gasto.empty:
            return pd.DataFrame()
        rub = str(nombre_rubro or "").strip().lower()
        pg = df_pend_gasto.copy()
        tg = pg.get("TIPO_GESTION", pd.Series("", index=pg.index)).fillna("").astype(str).str.upper()
        asu = pg.get("Asunto", pd.Series("", index=pg.index)).fillna("").astype(str).str.lower()
        sug = pg.get("Sugerencia_GASTO", pd.Series("", index=pg.index)).fillna("").astype(str).str.lower()
        pmatch = pg.get("_Persona_Match_GASTO", pd.Series("", index=pg.index)).fillna("").astype(str).str.strip().str.lower()

        if "vuelo" in rub or "pasaje" in rub:
            return pg[tg.str.startswith("01.")].copy()
        if "viat" in rub or "viát" in rub:
            return pg[tg.str.startswith("02.")].copy()
        if "peruano" in rub:
            return pg[tg.str.contains("PERUANO", na=False)].copy()
        if "practic" in rub:
            return pg[asu.str.contains("practic|subvenc", na=False)].copy()

        mask_base = (~tg.str.startswith(("01.", "02.", "03."))) & (~tg.str.contains("PERUANO", na=False))
        pers_rubro = set()
        if df_gasto is not None and not df_gasto.empty and col_gen_dyn and "Persona" in df_gasto.columns:
            sub_r = df_gasto[df_gasto[col_gen_dyn].fillna("").astype(str).str.strip().str.lower() == rub]
            pers_rubro = {
                str(p).strip().lower()
                for p in sub_r["Persona"].dropna().unique()
                if len(str(p).strip()) > 3
            }

        mask_pers = pd.Series(False, index=pg.index)
        for p_nom in pers_rubro:
            mask_pers |= (pmatch == p_nom) | sug.str.contains(re.escape(p_nom), na=False)

        if "taller" in rub:
            mask_kw = asu.str.contains("taller|refrigerio|catering|almuerzo|coffee", na=False)
        elif "consultor" in rub:
            mask_kw = asu.str.contains("consultor", na=False)
        elif "locac" in rub:
            mask_kw = asu.str.contains("locac|locación", na=False)
        else:
            raiz = rub[:6] if len(rub) >= 6 else rub
            mask_kw = asu.str.contains(re.escape(raiz), na=False) if raiz else pd.Series(False, index=pg.index)

        return pg[mask_base & (mask_pers | mask_kw)].copy()

    
    def _calcular_semaforo_tabs_siged():
        niveles = {}
        # 1. Por Imputar (GASTO): observable si hay pendientes, ok si está en 0
        niveles["🆕 Por Imputar"] = 2 if len(df_pend_gasto) > 0 else 4

        if df_gasto is None or df_gasto.empty:
            return niveles

        dg = df_gasto.copy()
        for cn_s in ["Monto.Dev.", "Monto.Por.Devengar", "Importe.Devengue", "Importe.Rendición", "Monto.Por.Rendir", "Monto.USD"]:
            dg[cn_s] = pd.to_numeric(dg[cn_s], errors="coerce").fillna(0.0) if cn_s in dg.columns else 0.0

        col_g_s = "Genérica" if "Genérica" in dg.columns else ("Generica" if "Generica" in dg.columns else None)
        s_gen_l = dg[col_g_s].fillna("").astype(str).str.lower() if col_g_s else pd.Series("", index=dg.index)
        s_est_g = dg.get("GASTO", pd.Series("", index=dg.index)).fillna("").astype(str).str.strip().str.upper()
        s_est_r = dg.get("RENDICIÓN", pd.Series("", index=dg.index)).fillna("").astype(str).str.strip().str.upper()
        s_dev_c = dg.get("Exp.Devengado", pd.Series("", index=dg.index)).fillna("").astype(str).str.strip().str.upper()
        s_ren_c = dg.get("Exp.Rendición", pd.Series("", index=dg.index)).fillna("").astype(str).str.strip().str.upper()
        s_ret_p = dg.get("Estado.De.Retorno.Al.PIM", pd.Series("", index=dg.index)).fillna("").astype(str).str.strip().str.lower()

        def _nivel_rubro_dev(sub):
            if sub.empty:
                return 4
            sg = sub.get("GASTO", pd.Series("", index=sub.index)).fillna("").astype(str).str.strip().str.upper()
            sd = sub.get("Exp.Devengado", pd.Series("", index=sub.index)).fillna("").astype(str).str.strip().str.upper()
            es_dev = (sg == "DEVENGADO") | (sub["Monto.Dev."] > 0.005)
            hay_descuadre = (es_dev & ((sub["Monto.Por.Devengar"] > 0.005) | (sg != "DEVENGADO") | (sub["Monto.Dev."] <= 0.005))).any()
            if hay_descuadre:
                return 1
            hay_obs = (es_dev & (~sd.str.startswith("202"))).any()
            if hay_obs:
                return 2
            hay_seg = ((~es_dev) & sd.str.startswith("202")).any()
            return 3 if hay_seg else 4

        # Vuelos
        m_vue = (s_gen_l.str.contains("vuelo", na=False) | (dg["Monto.USD"].abs() > 0)) & (~s_gen_l.str.contains("viat|viát|practic", na=False))
        niv_vue = _nivel_rubro_dev(dg[m_vue])
        if not _filtrar_por_imputar_por_rubro("vuelos").empty:
            niv_vue = min(niv_vue, 2)
        niveles["✈️ Vuelos (USD/PEN)"] = niv_vue

        # Viáticos
        m_via = s_gen_l.str.contains("viat|viát", na=False) & (~s_gen_l.str.contains("practic", na=False))
        sub_via = dg[m_via].copy()
        niv_via = _nivel_rubro_dev(sub_via)
        if not _filtrar_por_imputar_por_rubro("viaticos").empty:
            niv_via = min(niv_via, 2)
        niveles["🧳 Viáticos"] = niv_via




        # Rendiciones, Rendiciones Pendientes y Bitácora Observaciones (sobre Viáticos)
        hoy_l = pd.Timestamp.now(tz="America/Lima").date()
        niv_rend, niv_rpend, niv_bit = 4, 4, 4
        if not sub_via.empty:
            dt_fin_s = sub_via.get("Fecha.Fin", pd.Series("", index=sub_via.index)).apply(
                lambda x: pd.to_datetime(x, unit="D", origin="1899-12-30")
                if isinstance(x, (int, float)) and x > 20000
                else pd.to_datetime(str(x).strip(), dayfirst=True, errors="coerce")
            )
            dt_dev_s = sub_via.get("Fecha.Devengue", pd.Series("", index=sub_via.index)).apply(
                lambda x: pd.to_datetime(x, unit="D", origin="1899-12-30")
                if isinstance(x, (int, float)) and x > 20000
                else pd.to_datetime(str(x).strip(), dayfirst=True, errors="coerce")
            )
            for ix_s, rs in sub_via.iterrows():
                er = str(rs.get("RENDICIÓN", "")).strip().upper()
                eg = str(rs.get("GASTO", "")).strip().upper()
                xr = str(rs.get("Exp.Rendición", "")).strip().upper()
                rp = str(rs.get("Estado.De.Retorno.Al.PIM", "")).strip().lower()
                dfi = dt_fin_s.loc[ix_s]
                ddv = dt_dev_s.loc[ix_s]
                d_hab = int(np.busday_count(dfi.date(), hoy_l)) if (pd.notna(dfi) and hoy_l > dfi.date()) else 0

                if eg == "DEVENGADO" and pd.notna(ddv) and pd.notna(dfi) and ddv.date() >= dfi.date():
                    niv_bit = min(niv_bit, 0)  # ⛔ Grave: devengado el último día o post-comisión
                if (not xr.startswith("202")) and ("pagad" not in er.lower()) and d_hab > 5:
                    niv_rend = min(niv_rend, 1)
                    niv_rpend = min(niv_rpend, 1)
                    niv_bit = min(niv_bit, 1)
                elif (not xr.startswith("202")) and ("pagad" not in er.lower()) and d_hab in (4, 5):
                    niv_rend = min(niv_rend, 2)
                    niv_rpend = min(niv_rpend, 2)
                    niv_bit = min(niv_bit, 2)
                elif xr.startswith("202") and ("pagad" not in er.lower()):
                    niv_rend = min(niv_rend, 2)
                elif ("pagad" in er.lower()) and ("devuelto" not in rp):
                    niv_rend = min(niv_rend, 3)
                    niv_bit = min(niv_bit, 3)


        niveles["🧾 Rendiciones"] = niv_rend
        niveles["⏰ Por Rendir"] = niv_rpend
        niveles["🛡️ Bitácora Observaciones"] = niv_bit

        n_pd_open = int(s_est_g.eq("POR DEVENGAR").sum() + s_est_r.eq("RENDICIONES POR PAGAR").sum())
        niv_pd_cons = 3 if n_pd_open > 0 else 4
        if s_est_r.eq("RENDICIONES POR PAGAR").any():
            niv_pd_cons = min(niv_pd_cons, niv_rend)
        for _, r_pd_s in dg[s_est_g.eq("POR DEVENGAR")].iterrows():
            if float(r_pd_s.get("Monto.Dev.", 0.0) or 0.0) > 0.005:
                niv_pd_cons = min(niv_pd_cons, 1)
                break
            cod_pd_s = str(r_pd_s.get("Exp.Devengado", "")).strip().upper() or str(r_pd_s.get("Exp.Solicitud", "")).strip().upper()
            if cod_pd_s.startswith("202"):
                niv_pd_cons = min(niv_pd_cons, 3)
        niveles["⏳ Por Devengar"] = niv_pd_cons

        
        # Pestañas dinámicas por genérica (consultoría, locación, peruano, practicantes, talleres, etc.)
        if col_g_s:
            for g_nom in otras_genericas:
                sub_g = dg[dg[col_g_s].fillna("").astype(str).str.strip() == g_nom]
                niv_g = _nivel_rubro_dev(sub_g)
                if not _filtrar_por_imputar_por_rubro(g_nom).empty:
                    niv_g = min(niv_g, 2)
                niveles[f"📁 {g_nom}"] = niv_g
        return niveles

    titulos_tabs_siged = [
        "🔎 Buscador Global",
        "✅ Imputados",
        "🆕 Por Imputar",
        "🚫 Anulados",
        "📅 Otros / Diario",
        "📊 Por Tipo de Gestión",
        "⚖️ Cuadre Mensual",
        "📑 Ejecución",
        "✅ Devengado",
        "⏳ Por Devengar",
        "✈️ Vuelos (USD/PEN)",
        "🧳 Viáticos",
        "🧾 Rendiciones",
        "⏰ Por Rendir",
        "🛡️ Bitácora Observaciones"
    ] + [f"📁 {g}" for g in otras_genericas]

    mapa_niveles_siged = _calcular_semaforo_tabs_siged()

    def _fmt_label_tab_siged(id_tab):
        nombre_sin_icono = id_tab.split(" ", 1)[1] if " " in id_tab else id_tab
        if id_tab not in mapa_niveles_siged:
            return id_tab
        return f"{_icono_por_nivel(mapa_niveles_siged[id_tab])} {nombre_sin_icono}"

    from contextlib import nullcontext
    @st.fragment
    def _render_subtabs_siged():
    
        sub_url = st.query_params.get("sub", "")
        if "nav_subtab_siged" not in st.session_state:
            st.session_state["nav_subtab_siged"] = sub_url if sub_url in titulos_tabs_siged else titulos_tabs_siged[0]
        elif st.session_state["nav_subtab_siged"] not in titulos_tabs_siged:
            st.session_state["nav_subtab_siged"] = titulos_tabs_siged[0]

        def _sync_url_sub():
            st.query_params["mod"] = "siged"
            if st.session_state.get("nav_subtab_siged"):
                st.query_params["sub"] = st.session_state["nav_subtab_siged"]

        subtab_siged = st.segmented_control(
            "Vista SIGED & Gasto",
            titulos_tabs_siged,
            format_func=_fmt_label_tab_siged,
            key="nav_subtab_siged",
            on_change=_sync_url_sub,
            label_visibility="collapsed"
        )
        if not subtab_siged:
            subtab_siged = titulos_tabs_siged[0]
    
        def _ctx_tab(nombre):
            return nullcontext() if subtab_siged == nombre else None
    
        t_buscador = _ctx_tab("🔎 Buscador Global")
        t_imputados = _ctx_tab("✅ Imputados")
        t_bandeja = _ctx_tab("🆕 Por Imputar")
        t_anulados = _ctx_tab("🚫 Anulados")
        t_diario = _ctx_tab("📅 Otros / Diario")
        t_gestion = _ctx_tab("📊 Por Tipo de Gestión")
        t_cuadre = _ctx_tab("⚖️ Cuadre Mensual")
        t_ejec2 = _ctx_tab("📑 Ejecución")
        t_devengado = _ctx_tab("✅ Devengado")
        t_por_dev = _ctx_tab("⏳ Por Devengar")
        t_vuelos = _ctx_tab("✈️ Vuelos (USD/PEN)")
        t_viaticos = _ctx_tab("🧳 Viáticos")
        t_rendiciones = _ctx_tab("🧾 Rendiciones")
        t_rend_pend = _ctx_tab("⏰ Por Rendir")
        t_bitacora_obs = _ctx_tab("🛡️ Bitácora Observaciones")
        tabs_otras_genericas = [(g, _ctx_tab(f"📁 {g}")) for g in otras_genericas]

    
    
    
    
    
        if t_buscador is not None:
            def limpiar_buscador_google():
                st.session_state.buscador_google_siged = ""
    
            c_busq, c_limp_busq = st.columns([5.2, 0.85])
            with c_busq:
                query_google = st.text_input(
                    "Buscador Global SIGED & GASTO",
                    placeholder="🔎 Buscar tipo Google: ej. 'SIAF 5420', '2026-E01-04512', 'OS 124', proveedor o palabras del asunto...",
                    key="buscador_google_siged",
                    label_visibility="collapsed"
                )
            with c_limp_busq:
                st.button("🧹 Limpiar", use_container_width=True, key="btn_limp_google", on_click=limpiar_buscador_google)
    
    
            if not (query_google and query_google.strip()):
                st.info("Escribe un número de expediente (`2026-I01...`), código SIAF (`SIAF 3459`), Orden de Servicio (`OS 853`), nombre de persona o palabra clave del asunto para buscar en todo el universo SIGED + GASTO.")
            else:
                registrar_evento_forense(f"Buscó SIGED: '{query_google.strip()[:30]}'")
                df_u_imp = df_imputados.copy() if not df_imputados.empty else pd.DataFrame()
                if not df_u_imp.empty:
                    df_u_imp["Estado_Cruce"] = "✅ IMPUTADO (" + df_u_imp["Etapa_GASTO"].astype(str) + ")"
    
                exps_ya_en_u = set(df_u_imp["Número de registro"]) if not df_u_imp.empty else set()
    
                df_u_pg = df_pend_gasto[~df_pend_gasto["Número de registro"].isin(exps_ya_en_u)].copy() if not df_pend_gasto.empty else pd.DataFrame()
                if not df_u_pg.empty:
                    df_u_pg["Estado_Cruce"] = "🆕 POR IMPUTAR (" + df_u_pg["TIPO_GESTION"].fillna("").astype(str) + ")"
                    df_u_pg["Etapa_GASTO"] = "Pendiente registro"
                    df_u_pg["SIAF"] = ""
                    df_u_pg["OS"] = ""
                    df_u_pg["Persona_GASTO"] = ""
                    df_u_pg["Expedientes_Relacionados"] = df_u_pg.get("Sugerencia_GASTO", "")
                    exps_ya_en_u.update(df_u_pg["Número de registro"])
    
                df_u_ot = df_otros_siged[~df_otros_siged["Número de registro"].isin(exps_ya_en_u)].copy() if not df_otros_siged.empty else pd.DataFrame()
                if not df_u_ot.empty:
                    df_u_ot["Estado_Cruce"] = "📁 " + df_u_ot["TIPO_GESTION"].fillna("81. TÉCNICO RESIDUAL").astype(str)
                    df_u_ot["Etapa_GASTO"] = df_u_ot["TIPO_GESTION"].fillna("81. TÉCNICO RESIDUAL").astype(str)
                    df_u_ot["SIAF"] = ""
                    df_u_ot["OS"] = ""
                    df_u_ot["Persona_GASTO"] = ""
                    df_u_ot["Expedientes_Relacionados"] = ""
    
                df_universo = pd.concat([df_u_imp, df_u_pg, df_u_ot], ignore_index=True)
    
                if not df_universo.empty:
                    grupos_busq_g = {
                        "Expediente": ["Número de registro"],
                        "Tipo de Gestión": ["TIPO_GESTION", "SUBTIPO_TÉCNICO"],
                        "Asunto": ["Asunto"],
                        "Propietario / Ubicación": ["Ubicación Persona", "Ubicación Área"],
                        "Observación": ["Observación"],
                        "Administrado": ["Administrado"],
                        "Trazabilidad GASTO": ["Persona_GASTO", "SIAF", "OS", "Etapa_GASTO", "Expedientes_Relacionados"]
                    }
                    res_google, _, modo_g = buscar_universal_google(df_universo, query_google, grupos_busq_g)
                    if not res_google.empty:
                        res_google["Fecha de creación"] = res_google["Fecha_Creacion_DT"].dt.strftime("%d/%m/%Y").fillna(
                            res_google.get("Fecha de creación", "").fillna("").astype(str)
                        ) if "Fecha_Creacion_DT" in res_google.columns else res_google.get("Fecha de creación", "")
                        res_google["🔍 Coincidencia"] = res_google["_Donde"]
    
                    st.caption(f"🔎 Resultados ({modo_g}) para *«{query_google.strip()}»*: **{len(res_google):,}** coincidencias (ordenadas por relevancia)")
    
                    if res_google.empty:
                        st.warning("No se encontraron expedientes, SIAF ni asuntos que coincidan con la búsqueda.")
                    else:
    
                        cols_g_show = [
                            "Número de registro", "Fecha de creación", "Estado_Cruce", "🔍 Coincidencia",
                            "SIAF", "OS", "Persona_GASTO", "Asunto",
                            "Ubicación Área", "Ubicación Persona", "Expedientes_Relacionados"
                        ]
                        def _col_tiene_datos_g(col_nom):
                            if col_nom not in res_google.columns:
                                return False
                            vals_c = res_google[col_nom].fillna("").astype(str).str.strip()
                            return (~vals_c.str.lower().isin(["", "nan", "none", "-", "0"])).any()

                        cols_g_show = [c for c in cols_g_show if _col_tiene_datos_g(c)]

                        styler_g = (
                            res_google[cols_g_show].style
                            .set_table_styles([
                                {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.82rem"), ("table-layout", "auto")]},
                                {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "9px 10px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("text-align", "left !important"), ("white-space", "nowrap")]},
                                {"selector": "td", "props": [("padding", "8px 10px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)"), ("vertical-align", "top"), ("white-space", "normal !important"), ("word-break", "normal")]},
                                {"selector": "td:nth-child(1), td:nth-child(2)", "props": [("white-space", "nowrap !important"), ("font-weight", "700")]}
                            ])
                        )

                        html_g = f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_g.hide(axis='index').to_html()}</div>"
                        st.markdown(html_g, unsafe_allow_html=True)
    
        if t_imputados is not None:
            if df_imputados.empty:
                st.info("No se detectaron expedientes imputados en la pestaña GASTO.")
            else:
                etapas_disp = ["Todas las etapas"] + sorted(df_imputados["Etapa_GASTO"].dropna().unique().tolist())
                gens_disp = ["Todas las genéricas"] + sorted([g for g in df_imputados["Genérica_GASTO"].dropna().unique().tolist() if str(g).strip()])
                estados_disp = ["Todos los estados"] + sorted([e for e in df_imputados["Estado_GASTO"].dropna().unique().tolist() if str(e).strip()])
    
                def limpiar_imputados():
                    st.session_state.f_etapa_imp = "Todas las etapas"
                    st.session_state.f_gen_imp = "Todas las genéricas"
                    st.session_state.f_est_imp = "Todos los estados"
                    st.session_state.f_txt_imp = ""
    
                i1, i2, i3 = st.columns([1.2, 1.0, 1.0])
                with i1:
                    sel_etapa_i = st.selectbox("Etapa en GASTO", etapas_disp, key="f_etapa_imp")
                with i2:
                    sel_gen_i = st.selectbox("Genérica / Rubro GASTO", gens_disp, key="f_gen_imp")
                with i3:
                    sel_est_i = st.selectbox("Estado GASTO", estados_disp, key="f_est_imp")
    
                ib_txt, ib_limp = st.columns([5.2, 0.85])
                with ib_txt:
                    filtro_txt_i = st.text_input(
                        "Buscar en Imputados",
                        placeholder="🔎 Buscar en Imputados: ej. 'SIAF 3540', '2026-E01...', 'OS 930', persona o asunto...",
                        key="f_txt_imp",
                        label_visibility="collapsed"
                    )
                with ib_limp:
                    st.button("🧹 Limpiar", on_click=limpiar_imputados, use_container_width=True, key="btn_limp_imp")
                    
    
                df_imp_view = df_imputados.copy()
                if sel_etapa_i != "Todas las etapas":
                    df_imp_view = df_imp_view[df_imp_view["Etapa_GASTO"] == sel_etapa_i]
                if sel_gen_i != "Todas las genéricas":
                    df_imp_view = df_imp_view[df_imp_view["Genérica_GASTO"] == sel_gen_i]
                if sel_est_i != "Todos los estados":
                    df_imp_view = df_imp_view[df_imp_view["Estado_GASTO"] == sel_est_i]
                CAMPOS_IMP_LABELS = {
                    "Número de registro": "Expediente",
                    "SIAF": "SIAF",
                    "OS": "OS",
                    "Persona_GASTO": "Proveedor/Comisionado",
                    "Ubicación Persona": "Ubicación Persona",
                    "Ubicación Área": "Ubicación Área",
                    "Asunto": "Asunto",
                    "Observación": "Observación",
                    "Expedientes_Relacionados": "Relacionado"
                }
                df_imp_view, hay_busq_i = filtrar_y_marcar_coincidencia(df_imp_view, filtro_txt_i, CAMPOS_IMP_LABELS)
    
                df_imp_view["_Prio_Imp"] = df_imp_view["Estado_GASTO"].apply(
                    lambda x: 0 if "POR DEVENGAR" in str(x).upper() else 1
                )
                df_imp_view = df_imp_view.sort_values(
                    by=["_Prio_Imp", "Fecha_Creacion_DT", "Número de registro"],
                    ascending=[True, False, False],
                    na_position="last"
                ).drop(columns=["_Prio_Imp"])
    
                df_imp_view["Fecha de creación"] = df_imp_view["Fecha_Creacion_DT"].dt.strftime("%d/%m/%Y").fillna(
                    df_imp_view.get("Fecha de creación", "").fillna("").astype(str)
                )
                st.caption(f"Mostrando **{len(df_imp_view):,}** expedientes imputados en GASTO y sus vínculos entre etapas.")
    
                cols_imp_show = [
                    "Número de registro", "Fecha de creación", "Etapa_GASTO", "💰 Importe Clave",
                    "SIAF", "OS", "Persona_GASTO", "Genérica_GASTO", "Estado_GASTO",
                    "🔍 Coincidencia", "Asunto", "Expedientes_Relacionados"
                ]
                cols_imp_show = [c for c in cols_imp_show if c in df_imp_view.columns and (c != "🔍 Coincidencia" or hay_busq_i)]
    
                def estilo_estado_gasto(val):
                    v = str(val).upper()
                    if "RENDICIONES POR PAGAR" in v:
                        return "color: #DC2626; font-weight: 700;"
                    if "RENDICIONES PAGADAS" in v or ("DEVENGADO" in v and "POR" not in v):
                        return "color: #059669; font-weight: 700;"
                    if "POR DEVENGAR" in v or "PENDIENTE" in v:
                        return "color: #D97706; font-weight: 700;"
                    return "font-weight: 600;"
    
                def estilo_importe_clave(val):
                    v = str(val)
                    if "Rendición:" in v and "Devengue:" not in v:
                        return "color: #DC2626; font-weight: 800; white-space: nowrap !important;"
                    if "Rendición:" in v and "Devengue:" in v:
                        return "color: #B91C1C; font-weight: 800; white-space: nowrap !important;"
                    return "color: #0F172A; font-weight: 700; white-space: nowrap !important;"
    
                styler_imp = (
                    df_imp_view[cols_imp_show].style
                    .map(estilo_estado_gasto, subset=["Estado_GASTO"] if "Estado_GASTO" in cols_imp_show else [])
                    .map(estilo_importe_clave, subset=["💰 Importe Clave"] if "💰 Importe Clave" in cols_imp_show else [])
                    .set_table_styles([
                        {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.82rem"), ("table-layout", "auto")]},
                        {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "9px 10px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("text-align", "left !important"), ("white-space", "nowrap")]},
                        {"selector": "td", "props": [("padding", "8px 10px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)"), ("vertical-align", "top"), ("white-space", "normal !important"), ("word-break", "normal")]},
                        {"selector": "td:nth-child(1), td:nth-child(2)", "props": [("white-space", "nowrap !important"), ("font-weight", "700")]},
                        {"selector": "td:nth-child(4)", "props": [("white-space", "nowrap !important"), ("font-weight", "700"), ("color", "#0F172A")]},
                        {"selector": "td:nth-child(5), td:nth-child(6)", "props": [("white-space", "nowrap !important")]},
                        {"selector": "td:nth-last-child(2)", "props": [("min-width", "210px"), ("max-width", "350px")]},
                        {"selector": "td:last-child", "props": [("min-width", "220px"), ("max-width", "380px"), ("color", "#1E40AF")]}
                    ])
                )
                html_imp = f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_imp.hide(axis='index').to_html()}</div>"
                st.markdown(html_imp, unsafe_allow_html=True)  
    
        if t_anulados is not None:
            if df_anul_siged.empty:
                st.info("No se encontraron expedientes de la hoja ANULADOS dentro de SIGED_Consolidado.")
            else:
                df_an_v = df_anul_siged.copy()
                # Cruzar columnas adicionales de la hoja ANULADOS (ej. Motivo / Observación) si existen
                if not df_anul_hoja.empty and len(df_anul_hoja.columns) > 1:
                    col_a0 = df_anul_hoja.columns[0]
                    df_a_extra = df_anul_hoja.copy()
                    df_a_extra["_cod_a"] = df_a_extra[col_a0].astype(str).str.strip().str.upper()
                    cols_extra = [c for c in df_anul_hoja.columns[1:] if str(c).strip()]
                    if cols_extra:
                        df_a_extra["Motivo_ANULADOS"] = df_a_extra[cols_extra].fillna("").astype(str).agg(" | ".join, axis=1).str.strip(" |")
                        mapa_mot_a = df_a_extra.drop_duplicates("_cod_a").set_index("_cod_a")["Motivo_ANULADOS"].to_dict()
                        df_an_v["Motivo / Nota (ANULADOS)"] = df_an_v["Número de registro"].map(mapa_mot_a).fillna("")
    
                a1, a2 = st.columns([1.0, 1.3])
                with a1:
                    sel_area_a = st.selectbox("Área", ["Todas"] + sorted([x for x in df_an_v["Área"].dropna().unique() if str(x).strip()]), key="f_area_anul")
                with a2:
                    sel_tg_a = st.selectbox("Concepto / Gestión", ["Todos"] + sorted([x for x in df_an_v["TIPO_GESTION"].dropna().unique() if str(x).strip()]), key="f_tg_anul")
    
                ab_txt, ab_limp = st.columns([5.2, 0.85])
                with ab_txt:
                    txt_busq_a = st.text_input("Buscar en Anulados", placeholder="🔎 Buscar en Anulados: expediente, asunto, ubicación o motivo...", key="f_txt_anul", label_visibility="collapsed")
                with ab_limp:
                    if st.button("🧹 Limpiar", key="btn_limp_anul", use_container_width=True):
                        for k in ["f_area_anul", "f_tg_anul", "f_txt_anul"]:
                            st.session_state.pop(k, None)
                        st.rerun()
    
                if sel_area_a != "Todas":
                    df_an_v = df_an_v[df_an_v["Área"] == sel_area_a]
                if sel_tg_a != "Todos":
                    df_an_v = df_an_v[df_an_v["TIPO_GESTION"] == sel_tg_a]
                if txt_busq_a and txt_busq_a.strip():
                    t_a = txt_busq_a.strip().lower()
                    blob_a = df_an_v.fillna("").astype(str).agg(" ".join, axis=1).str.lower()
                    df_an_v = df_an_v[blob_a.str.contains(re.escape(t_a), na=False)]
    
    
                df_an_v = df_an_v.sort_values(by=["Fecha_Creacion_DT", "Número de registro"], ascending=[False, False], na_position="last")
                df_an_v["Fecha de creación"] = df_an_v["Fecha_Creacion_DT"].dt.strftime("%d/%m/%Y").fillna(df_an_v.get("Fecha de creación", "").fillna("").astype(str))
    
                cols_a_show = [
                    "Número de registro", "Fecha de creación", "Área", "TIPO_GESTION",
                    "Motivo / Nota (ANULADOS)", "Asunto", "Observación", "Ubicación Área", "Ubicación Persona"
                ]
                cols_a_show = [c for c in cols_a_show if c in df_an_v.columns]
    
                st.caption(f"Mostrando **{len(df_an_v):,}** expedientes anulados (cruzados entre hoja ANULADOS y SIGED).")
                styler_a = (
                    df_an_v[cols_a_show].style
                    .set_table_styles([
                        {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.82rem")]},
                        {"selector": "th", "props": [("background-color", "#FEF2F2"), ("color", "#991B1B"), ("font-weight", "700"), ("padding", "9px 10px"), ("border-bottom", "2px solid #FCA5A5"), ("text-align", "left !important"), ("white-space", "nowrap")]},
                        {"selector": "td", "props": [("padding", "7px 10px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)"), ("vertical-align", "top"), ("white-space", "normal !important")]},
                        {"selector": "td:nth-child(1), td:nth-child(2)", "props": [("white-space", "nowrap !important"), ("font-weight", "700")]},
                        {"selector": "td:nth-child(5), td:nth-child(6)", "props": [("min-width", "200px"), ("max-width", "350px")]}
                    ])
                )
                st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_a.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)
        
        
        if t_bandeja is not None:
            opciones_mes_g = construir_opciones_mes(df_pend_gasto)
            if "f_rubro_g" not in st.session_state:
                st.session_state.f_rubro_g = "Todos de GASTO"
            if "f_mes_g" not in st.session_state or st.session_state.f_mes_g not in opciones_mes_g:
                st.session_state.f_mes_g = "Todos los meses"
    
            opciones_dia_g = construir_opciones_dia(df_pend_gasto, st.session_state.f_mes_g)
            if "f_fec_g" not in st.session_state or st.session_state.f_fec_g not in opciones_dia_g:
                st.session_state.f_fec_g = "Todas las fechas"
            if "f_orig_g" not in st.session_state:
                st.session_state.f_orig_g = "Todas las áreas"
    
            def limpiar_bandeja_gasto():
                st.session_state.f_rubro_g = "Todos de GASTO"
                st.session_state.f_mes_g = "Todos los meses"
                st.session_state.f_fec_g = "Todas las fechas"
                st.session_state.f_orig_g = "Todas las áreas"
                st.session_state.f_txt_g = ""
    
            def on_change_mes_g():
                st.session_state.f_fec_g = "Todas las fechas"
    
            def on_change_dia_g():
                fec = st.session_state.f_fec_g
                if fec != "Todas las fechas" and len(fec) == 10:
                    st.session_state.f_mes_g = fec[3:]
    
            b1, b2, b3, b4 = st.columns([1.35, 0.95, 0.95, 1.05])
            with b1:
                f_rubro = st.selectbox("Concepto / Trámite", ["Todos de GASTO"] + rubros_gasto, key="f_rubro_g")
            with b2:
                sel_mes_g = st.selectbox("Mes", opciones_mes_g, key="f_mes_g", on_change=on_change_mes_g)
            with b3:
                opciones_dia_g = construir_opciones_dia(df_pend_gasto, sel_mes_g)
                sel_fec_g = st.selectbox("Fecha", opciones_dia_g, key="f_fec_g", on_change=on_change_dia_g)
            with b4:
                sel_orig_g = st.selectbox("Área / Flujo", opciones_origen, key="f_orig_g")
    
            gb_txt, gb_limp = st.columns([5.2, 0.85])
            with gb_txt:
                filtro_txt_g = st.text_input(
                    "Buscar en Por Imputar",
                    placeholder="🔎 Buscar en Por Imputar: ej. 'SIAF 5296', '2026-I01...', nombre o palabra del asunto...",
                    key="f_txt_g",
                    label_visibility="collapsed"
                )
            with gb_limp:
                st.button("🧹 Limpiar", on_click=limpiar_bandeja_gasto, use_container_width=True, key="btn_limp_g")
    
    
            df_b = df_pend_gasto.copy()
            df_b["_orden_tg"] = pd.to_numeric(df_b["TIPO_GESTION"].astype(str).str.extract(r"^(\d+)")[0], errors="coerce").fillna(9999)
            df_b = df_b.sort_values(by=["_orden_tg", "Número de registro"])
    
            if f_rubro != "Todos de GASTO":
                df_b = df_b[df_b["TIPO_GESTION"] == f_rubro]
            df_b = aplicar_filtro_mes_dia(df_b, sel_mes_g, sel_fec_g)
            df_b = aplicar_filtro_origen(df_b, sel_orig_g)
    
            CAMPOS_PG_LABELS = {
                "Número de registro": "Expediente",
                "TIPO_GESTION": "Rubro",
                "Asunto": "Asunto",
                "Observación": "Observación",
                "Ubicación Área": "Ubicación Área",
                "Ubicación Persona": "Ubicación Persona",
                "Sugerencia_GASTO": "Sugerencia GASTO"
            }
            df_b, hay_busq_g = filtrar_y_marcar_coincidencia(df_b, filtro_txt_g, CAMPOS_PG_LABELS)
            if df_b.empty:
                st.success("🎉 ¡Cero expedientes pendientes para los filtros seleccionados!")
            else:
                df_b_show = df_b.copy()
                if "Administrado" in df_b_show.columns:
                    adm_s = (
                        df_b_show["Administrado"]
                        .fillna("")
                        .astype(str)
                        .str.replace(r"\s*\([^)]*\)", "", regex=True)
                        .str.strip()
                    )
                    mask_adm = (~adm_s.isin(["", "0", "nan", "None", "-"])) & (
                        df_b_show["Número de registro"].astype(str).str.contains("-E", case=False, na=False) | (adm_s != "")
                    )
                    df_b_show.loc[mask_adm, "Asunto"] = (
                        df_b_show.loc[mask_adm, "Asunto"].fillna("").astype(str).str.strip()
                        + " — " + adm_s[mask_adm]
                    )
                df_b_show["TIPO_GESTION"] = df_b_show["TIPO_GESTION"].astype(str).str.replace(r"^(\d+)\.\s*", r"\1 | ", regex=True)
                df_b_show["Fecha de creación"] = df_b_show["Fecha_Creacion_DT"].dt.strftime("%d/%m/%Y").fillna("")
                cols_ver = ["Número de registro", "Fecha de creación", "Área", "TIPO_GESTION", "🔍 Coincidencia", "Asunto", "Ubicación Área", "Ubicación Persona", "Sugerencia_GASTO"]
                cols_ver = [c for c in cols_ver if c in df_b_show.columns and (c != "🔍 Coincidencia" or hay_busq_g)]            
                styler_b = (
                    df_b_show[cols_ver].style
                    .set_table_styles([
                        {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.82rem")]},
                        {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "9px 10px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("text-align", "left !important"), ("white-space", "nowrap")]},
                        {"selector": "td", "props": [("padding", "7px 10px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)"), ("vertical-align", "top")]},
                        {"selector": "th:nth-child(5), td:nth-child(5)", "props": [("min-width", "160px"), ("max-width", "320px"), ("white-space", "normal !important")]},
                        {"selector": "th:nth-child(8), td:nth-child(8)", "props": [("min-width", "160px"), ("max-width", "280px"), ("white-space", "normal !important")]}
                    ])
                )
                html_b = f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_b.hide(axis='index').to_html()}</div>"
                st.markdown(html_b, unsafe_allow_html=True)
                
    
    
        if t_diario is not None:
            tipos_disp = ["Todos los demás"] + sorted(df_otros_siged["TIPO_GESTION"].dropna().astype(str).unique().tolist())
            opciones_mes_o = construir_opciones_mes(df_otros_siged)
    
            if "f_tipo_o" not in st.session_state or st.session_state.f_tipo_o not in tipos_disp:
                st.session_state.f_tipo_o = "Todos los demás"
            if "f_mes_o" not in st.session_state or st.session_state.f_mes_o not in opciones_mes_o:
                st.session_state.f_mes_o = "Todos los meses"
    
            opciones_dia_o = construir_opciones_dia(df_otros_siged, st.session_state.f_mes_o)
            fec_default_o = opciones_dia_o[1] if len(opciones_dia_o) > 1 else "Todas las fechas"
    
            if "f_fec_o" not in st.session_state or st.session_state.f_fec_o not in opciones_dia_o:
                st.session_state.f_fec_o = fec_default_o
            if "f_orig_o" not in st.session_state:
                st.session_state.f_orig_o = "Todas las áreas"
    
            def limpiar_explorador_otros():
                st.session_state.f_tipo_o = "Todos los demás"
                st.session_state.f_mes_o = "Todos los meses"
                st.session_state.f_fec_o = fec_default_o
                st.session_state.f_orig_o = "Todas las áreas"
                st.session_state.f_txt_o = ""
                
            def on_change_mes_o():
                st.session_state.f_fec_o = "Todas las fechas"
    
            def on_change_dia_o():
                fec = st.session_state.f_fec_o
                if fec != "Todas las fechas" and len(fec) == 10:
                    st.session_state.f_mes_o = fec[3:]
    
            f1, f2, f3, f4 = st.columns([1.35, 0.95, 0.95, 1.05])
            with f1:
                f_tipo_otro = st.selectbox("Concepto / TIPO_GESTION", tipos_disp, key="f_tipo_o")
            with f2:
                sel_mes_o = st.selectbox("Mes", opciones_mes_o, key="f_mes_o", on_change=on_change_mes_o)
            with f3:
                opciones_dia_o = construir_opciones_dia(df_otros_siged, sel_mes_o)
                sel_fec_o = st.selectbox("Fecha", opciones_dia_o, key="f_fec_o", on_change=on_change_dia_o)
            with f4:
                sel_orig_o = st.selectbox("Área / Flujo", opciones_origen, key="f_orig_o")
    
            ob_txt, ob_limp = st.columns([5.2, 0.85])
            with ob_txt:
                filtro_txt_o = st.text_input(
                    "Buscar en Otros / Diario",
                    placeholder="🔎 Buscar en Otros / Diario: ej. '2026-E01...', 'PAC', 'VACACIONES', 'SEDAPAL', ubicación o asunto...",
                    key="f_txt_o",
                    label_visibility="collapsed"
                )
            with ob_limp:
                st.button("🧹 Limpiar", on_click=limpiar_explorador_otros, use_container_width=True, key="btn_limp_o")
    
    
            df_d = df_otros_siged.copy()
            if f_tipo_otro != "Todos los demás":
                df_d = df_d[df_d["TIPO_GESTION"] == f_tipo_otro]
            df_d = aplicar_filtro_mes_dia(df_d, sel_mes_o, sel_fec_o)
            df_d = aplicar_filtro_origen(df_d, sel_orig_o)
    
    
            CAMPOS_OT_LABELS = {
                "Número de registro": "Expediente",
                "TIPO_GESTION": "Concepto",
                "Asunto": "Asunto",
                "Observación": "Observación",
                "Ubicación Área": "Ubicación Área",
                "Ubicación Persona": "Ubicación Persona",
                "Administrado": "Administrado"
            }
            df_d, hay_busq_o = filtrar_y_marcar_coincidencia(df_d, filtro_txt_o, CAMPOS_OT_LABELS)
            
    
            df_d["_orden_tg"] = pd.to_numeric(df_d["TIPO_GESTION"].astype(str).str.extract(r"^(\d+)")[0], errors="coerce").fillna(9999)
            df_d = df_d.sort_values(by=["Fecha_Creacion_DT", "_orden_tg", "Número de registro"], ascending=[False, True, True])
    
            if df_d.empty:
                st.info("No ingresaron expedientes de estas categorías para los filtros seleccionados.")
            else:
                st.caption(f"Mostrando **{len(df_d)}** expedientes encontrados.")
                df_d_show = df_d.copy()
                df_d_show["TIPO_GESTION"] = df_d_show["TIPO_GESTION"].astype(str).str.replace(r"^(\d+)\.\s*", r"\1 | ", regex=True)
                df_d_show["Fecha de creación"] = df_d_show["Fecha_Creacion_DT"].dt.strftime("%d/%m/%Y").fillna("")
                cols_ver_d = ["Número de registro", "Fecha de creación", "Área", "TIPO_GESTION", "🔍 Coincidencia", "Asunto", "Ubicación Área", "Ubicación Persona"]
                cols_ver_d = [c for c in cols_ver_d if c in df_d_show.columns and (c != "🔍 Coincidencia" or hay_busq_o)]
                styler_d = (
                    df_d_show[cols_ver_d].style
                    .set_table_styles([
                        {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.82rem")]},
                        {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "9px 10px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("text-align", "left !important"), ("white-space", "nowrap")]},
                        {"selector": "td", "props": [("padding", "7px 10px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)"), ("vertical-align", "top")]},
                        {"selector": "th:nth-child(5), td:nth-child(5)", "props": [("min-width", "160px"), ("max-width", "340px"), ("white-space", "normal !important")]}
                    ])
                )
                html_d = f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_d.hide(axis='index').to_html()}</div>"
                st.markdown(html_d, unsafe_allow_html=True)
    
        
        if t_gestion is not None:
            def limpiar_busq_gestion():
                st.session_state.f_txt_gestion = ""
    
            tg_txt, tg_limp = st.columns([5.2, 0.85])
            with tg_txt:
                q_tg = st.text_input(
                    "Buscar estadística por Tipo de Gestión",
                    placeholder="🔎 Buscar estadística por Tipo de Gestión: ej. nombre de persona, SIAF, OS, proveedor o palabra clave...",
                    key="f_txt_gestion",
                    label_visibility="collapsed"
                )
            with tg_limp:
                st.button("🧹 Limpiar", on_click=limpiar_busq_gestion, use_container_width=True, key="btn_limp_tg")
    
            df_tg_dre = df_siged.drop_duplicates(subset=["Número de registro"]).copy()
            exps_en_dre = set(df_tg_dre["Número de registro"])
    
            # Incorporar los expedientes de UA (Imputados + Por Imputar) que no están en DRE/SDEM/SRT para cuadrar el Total Universo (5,824)
            lotes_ua_tg = []
            if not df_imputados.empty:
                df_imp_ua_extra = df_imputados[~df_imputados["Número de registro"].isin(exps_en_dre)].drop_duplicates(subset=["Número de registro"]).copy()
                if not df_imp_ua_extra.empty:
                    def _clasif_ua_row(r):
                        tg_orig = str(r.get("TIPO_GESTION", "")).strip()
                        if tg_orig and tg_orig not in ["IMPUTADO EN GASTO", "81. TÉCNICO RESIDUAL", ""]:
                            return tg_orig if "(UA)" in tg_orig else f"{tg_orig} (UA)"
                        tg_calc, _ = clasificar_tipo_gestion(r)
                        if tg_calc == "01. PASAJES" or "pasaje" in str(r.get("Genérica_GASTO", "")).lower() or "vuelo" in str(r.get("Genérica_GASTO", "")).lower():
                            return "01. PASAJES (DEVENGUE UA)"
                        return f"{tg_calc} (UA)"
                    df_imp_ua_extra["TIPO_GESTION"] = df_imp_ua_extra.apply(_clasif_ua_row, axis=1)
                    lotes_ua_tg.append(df_imp_ua_extra)
                    exps_en_dre.update(df_imp_ua_extra["Número de registro"])
    
            if not df_pend_gasto.empty:
                df_pg_ua_extra = df_pend_gasto[~df_pend_gasto["Número de registro"].isin(exps_en_dre)].drop_duplicates(subset=["Número de registro"]).copy()
                if not df_pg_ua_extra.empty:
                    df_pg_ua_extra["TIPO_GESTION"] = df_pg_ua_extra["TIPO_GESTION"].apply(
                        lambda x: x if "(UA)" in str(x) else f"{x} (UA)"
                    )
                    lotes_ua_tg.append(df_pg_ua_extra)
    
            df_tg_univ = pd.concat([df_tg_dre] + lotes_ua_tg, ignore_index=True).drop_duplicates(subset=["Número de registro"])
    
            if not df_imputados.empty:
                mapa_imp_tg = df_imputados.drop_duplicates(subset=["Número de registro"]).set_index("Número de registro")[
                    ["Persona_GASTO", "SIAF", "OS", "Etapa_GASTO", "Estado_GASTO", "💰 Importe Clave", "Expedientes_Relacionados"]
                ].to_dict(orient="index")
                for col_imp_extra in ["Persona_GASTO", "SIAF", "OS", "Etapa_GASTO", "Estado_GASTO", "💰 Importe Clave", "Expedientes_Relacionados"]:
                    df_tg_univ[col_imp_extra] = df_tg_univ["Número de registro"].map(
                        lambda x, c=col_imp_extra: mapa_imp_tg.get(x, {}).get(c, "")
                    )
            else:
                for col_imp_extra in ["Persona_GASTO", "SIAF", "OS", "Etapa_GASTO", "Estado_GASTO", "💰 Importe Clave", "Expedientes_Relacionados"]:
                    df_tg_univ[col_imp_extra] = ""
    
            mapa_sug_pg = {}
            if not df_pend_gasto.empty and "Sugerencia_GASTO" in df_pend_gasto.columns:
                mapa_sug_pg = df_pend_gasto.drop_duplicates(subset=["Número de registro"]).set_index("Número de registro")["Sugerencia_GASTO"].to_dict()
            df_tg_univ["_Sug_PG"] = df_tg_univ["Número de registro"].map(lambda x: mapa_sug_pg.get(x, ""))
    
            hay_filtro_tg = bool(q_tg and q_tg.strip())
            if hay_filtro_tg:
                grupos_campos_tg = {
                    "Expediente": ["Número de registro"],
                    "Tipo de Gestión": ["TIPO_GESTION", "SUBTIPO_TÉCNICO"],
                    "Asunto": ["Asunto"],
                    "Propietario / Ubicación": ["Ubicación Persona", "Ubicación Área"],
                    "Observación": ["Observación"],
                    "Administrado": ["Administrado"],
                    "Trazabilidad GASTO": ["Persona_GASTO", "SIAF", "OS", "Etapa_GASTO", "Expedientes_Relacionados"]
                }
                df_tg_filt, _, modo_tg = buscar_universal_google(df_tg_univ, q_tg, grupos_campos_tg)
                if not df_tg_filt.empty:
                    st.caption(f"📊 Estadística y Brief Documental ({modo_tg}) para *«{q_tg.strip()}»*: **{len(df_tg_filt):,}** expedientes únicos encontrados (ordenados por relevancia).")
                else:
                    st.warning(f"No se encontraron expedientes que coincidan con «{q_tg.strip()}».")
            else:
                df_tg_filt = df_tg_univ.copy()
    
            if not df_tg_filt.empty:
                df_tg_filt["_Es_Imp"] = df_tg_filt["Número de registro"].isin(exps_gasto_set).astype(int)
                df_tg_filt["_Es_SinImp"] = (~df_tg_filt["Número de registro"].isin(exps_gasto_set)).astype(int)
    
                if hay_filtro_tg:
                    def _esc_html(s):
                        return str(s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    
                    def _formatear_item_brief(r):
                        cod = _esc_html(r.get("Número de registro", ""))
                        fec = r["Fecha_Creacion_DT"].strftime("%d/%m/%Y") if pd.notna(r.get("Fecha_Creacion_DT")) else str(r.get("Fecha de creación", "")).strip()
                        fec = _esc_html(fec if fec else "Sin fecha")
                        asunto = _esc_html(str(r.get("Asunto", "")).strip())
                        u_area = str(r.get("Ubicación Área", "")).strip()
                        u_pers = str(r.get("Ubicación Persona", "")).strip()
                        tenedor = _esc_html(f"{u_area} - {u_pers}".strip(" -") if (u_area or u_pers) else "Sin ubicación")
                        donde = _esc_html(str(r.get("_Donde", "")).strip())
                        exps_pg_set = set(df_pend_gasto["Número de registro"]) if not df_pend_gasto.empty else set()
                        badge_bandeja = ""
                        if r.get("_Es_Imp") != 1:
                            cod_raw = str(r.get("Número de registro", "")).strip().upper()
                            if cod_raw in exps_anul_siged:
                                badge_bandeja = " <span style='background:#FEE2E2; color:#991B1B; padding:1px 6px; border-radius:6px; font-weight:700; font-size:0.75rem;'>🚫 Anulados</span>"
                            elif cod_raw in exps_pg_set:
                                badge_bandeja = " <span style='background:#FEF3C7; color:#92400E; padding:1px 6px; border-radius:6px; font-weight:700; font-size:0.75rem;'>🆕 Por Imputar</span>"
                            else:
                                badge_bandeja = " <span style='background:#E0E7FF; color:#3730A3; padding:1px 6px; border-radius:6px; font-weight:700; font-size:0.75rem;'>📅 Otros / Diario</span>"
    
                        trazas = []
                        if r.get("_Es_Imp") == 1:
                            etp = str(r.get("Etapa_GASTO", "")).strip()
                            est_g = str(r.get("Estado_GASTO", "")).strip()
                            imp_c = str(r.get("💰 Importe Clave", "")).strip()
                            siaf_c = str(r.get("SIAF", "")).strip()
                            os_c = str(r.get("OS", "")).strip()
                            rels_c = str(r.get("Expedientes_Relacionados", "")).strip()
                            partes_g = [x for x in [etp, est_g, imp_c, f"SIAF {siaf_c}" if siaf_c else "", os_c] if x]
                            if partes_g:
                                trazas.append("GASTO: " + " | ".join(partes_g))
                            if rels_c and rels_c != "Sin otros expedientes en fila":
                                trazas.append(f"Vínculos: {rels_c}")
                        else:
                            sug = str(r.get("_Sug_PG", "")).strip()
                            if sug and sug != "🆕 Nuevo registro para GASTO":
                                trazas.append(sug)
    
                        obs_s = str(r.get("Observación", "")).strip()
                        if obs_s and obs_s.lower() not in ["nan", "none", "-"]:
                            trazas.append(f"Obs SIGED: {obs_s}")
    
                        traza_txt = f" | <b>Trazabilidad:</b> {_esc_html(' ; '.join(trazas))}" if trazas else ""
                        return (
                            f"<div style='margin: 3px 0 5px 8px; line-height: 1.38;'>"
                            f"• <b>{cod}</b>{badge_bandeja} ({fec} | <i>{asunto}</i> | <b>Lo tiene hoy:</b> {tenedor} | <b>Coincide en:</b> {donde}{traza_txt})"
                            f"</div>"
                        )
    
                    def construir_brief_grupo(sub_df):
                        sub_ord = sub_df.sort_values(by=["Fecha_Creacion_DT", "Número de registro"], ascending=[False, False], na_position="last")
                        imp_df = sub_ord[sub_ord["_Es_Imp"] == 1]
                        sin_df = sub_ord[sub_ord["_Es_SinImp"] == 1]
    
                        bloques = []
                        if not imp_df.empty:
                            items_imp = "".join(_formatear_item_brief(r) for _, r in imp_df.iterrows())
                            bloques.append(f"<div style='color: #065F46; font-weight: 700; margin-bottom: 2px;'>✅ Imputados ({len(imp_df):,}):</div>{items_imp}")
                        if not sin_df.empty:
                            items_sin = "".join(_formatear_item_brief(r) for _, r in sin_df.iterrows())
                            margen_top = "margin-top: 8px;" if bloques else ""
                            bloques.append(f"<div style='color: #92400E; font-weight: 700; {margen_top} margin-bottom: 2px;'>🆕 Sin imputar ({len(sin_df):,}):</div>{items_sin}")
                        return "".join(bloques)
    
                    res_tg = df_tg_filt.groupby("TIPO_GESTION", as_index=False).agg(
                        Total_SIGED=("Número de registro", "count"),
                        Imputados=("_Es_Imp", "sum"),
                        Sin_Imputar=("_Es_SinImp", "sum")
                    ).sort_values("Total_SIGED", ascending=False)
    
                    mapa_det_tg = {
                        tg: construir_brief_grupo(sub)
                        for tg, sub in df_tg_filt.groupby("TIPO_GESTION")
                    }
                    res_tg["Detalle de Coincidencias (Brief Documental)"] = res_tg["TIPO_GESTION"].map(mapa_det_tg)
    
                    conteos_glob = df_tg_filt["_Donde"].value_counts()
                    resumen_global_donde = "<b>Resumen global de coincidencias:</b> " + " | ".join([f"{k}: {v:,}" for k, v in conteos_glob.items()])
                    tot_tg = pd.DataFrame([{
                        "TIPO_GESTION": "TOTAL GENERAL",
                        "Total_SIGED": int(res_tg["Total_SIGED"].sum()),
                        "Imputados": int(res_tg["Imputados"].sum()),
                        "Sin_Imputar": int(res_tg["Sin_Imputar"].sum()),
                        "Detalle de Coincidencias (Brief Documental)": resumen_global_donde
                    }])
                else:
                    res_tg = df_tg_filt.groupby("TIPO_GESTION", as_index=False).agg(
                        Total_SIGED=("Número de registro", "count"),
                        Imputados=("_Es_Imp", "sum"),
                        Sin_Imputar=("_Es_SinImp", "sum")
                    ).sort_values("Total_SIGED", ascending=False)
    
                    tot_tg = pd.DataFrame([{
                        "TIPO_GESTION": "TOTAL GENERAL",
                        "Total_SIGED": int(res_tg["Total_SIGED"].sum()),
                        "Imputados": int(res_tg["Imputados"].sum()),
                        "Sin_Imputar": int(res_tg["Sin_Imputar"].sum())
                    }])
    
                res_tg["Imputados"] = res_tg["Imputados"].astype(int)
                res_tg["Sin_Imputar"] = res_tg["Sin_Imputar"].astype(int)
                res_tg["_orden_num"] = pd.to_numeric(
                    res_tg["TIPO_GESTION"].astype(str).str.extract(r"^(\d+)")[0],
                    errors="coerce"
                ).fillna(9999)
                res_tg = res_tg.sort_values(
                    by=["_orden_num", "TIPO_GESTION"],
                    ascending=[True, True]
                ).drop(columns=["_orden_num"])
                res_tg["TIPO_GESTION"] = res_tg["TIPO_GESTION"].astype(str).str.replace(r"^(\d+)\.\s*", r"\1 | ", regex=True)
                res_tg["Imputados"] = res_tg["Imputados"].astype(int)
                res_tg["Sin_Imputar"] = res_tg["Sin_Imputar"].astype(int)
                
                res_tg_show = pd.concat([res_tg, tot_tg], ignore_index=True)
    
    
                def estilo_fila_tg(row):
                    if str(row["TIPO_GESTION"]) == "TOTAL GENERAL":
                        return ["background-color: #DBEAFE; color: #1E3A8A; font-weight: 800; border-top: 2px solid #93C5FD;"] * len(row)
                    return [""] * len(row)
    
                styler_tg = (
                    res_tg_show.style
                    .format({"Total_SIGED": "{:,}", "Imputados": "{:,}", "Sin_Imputar": "{:,}"})
                    .apply(estilo_fila_tg, axis=1)
                    .set_table_styles([
                        {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.82rem")]},
                        {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "9px 12px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)")]},
                        {"selector": "th:nth-child(1), td:nth-child(1)", "props": [("text-align", "left !important"), ("font-weight", "600"), ("white-space", "nowrap"), ("vertical-align", "top")]},
                        {"selector": "th:nth-child(2), th:nth-child(3), th:nth-child(4), td:nth-child(2), td:nth-child(3), td:nth-child(4)", "props": [("text-align", "right !important"), ("font-weight", "600"), ("white-space", "nowrap"), ("vertical-align", "top")]},
                        {"selector": "th:nth-child(5), td:nth-child(5)", "props": [("text-align", "left !important"), ("white-space", "normal !important"), ("word-break", "normal"), ("min-width", "380px"), ("vertical-align", "top")]},
                        {"selector": "td", "props": [("padding", "8px 12px"), ("border-bottom", "1px solid rgba(128,128,128,0.14)")]}
                    ])
                )
                st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_tg.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)
    
    
        # =========================================================================
        # FUNCIONES AUXILIARES DE FECHA, DIRECCIÓN Y TRAZABILIDAD (HOJA 8 Y HOJA 12)
        # =========================================================================
        def limpiar_puntos_texto(df, cols):
            df = df.copy()
            for c in cols:
                if c in df.columns:
                    df[c] = df[c].astype(str).apply(
                        lambda s: re.sub(r"(?<=[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9])\.(?=[A-Za-zÁÉÍÓÚÜÑáéíóúüñ])", " ", s)
                    )
            return df
    
        RENOMBRAR_CABECERAS_WEB = {
            "Fecha.Inicio": "Fecha Inicio",
            "Fecha.Fin": "Fecha Fin",
            "Exp.Solicitud": "Exp. Solicitud",
            "Exp.Devengado": "Exp. Devengado",
            "Exp.Rendición": "Exp. Rendición",
            "Fecha.Devengue": "Fecha Devengue",
            "Fecha.Proceso": "Fecha Proceso",
            "Fech.PagoMEF": "Fecha Pago MEF",
            "Estado.De.Retorno.Al.PIM": "Retorno PIM",
            "SIGED.Ubicación": "Ubicación SIGED",
            "Monto.USD": "Monto USD"
        }
    
        def formatear_cabeceras_ejecutivas(df):
            return df.rename(columns={k: v for k, v in RENOMBRAR_CABECERAS_WEB.items() if k in df.columns})
    
        def calcular_dias_habiles_desde(dt_fin):
            if pd.isna(dt_fin):
                return None
            hoy_lima = pd.Timestamp.now(tz="America/Lima").date()
            f_fin = dt_fin.date()
            if hoy_lima <= f_fin:
                return 0
            return int(np.busday_count(f_fin, hoy_lima))
    
        def ordenar_tabla_operativa(df, col_estado, col_fecha):
            def _prio(row):
                sit = str(row.get("Situación / Ajuste", ""))
                est = str(row.get(col_estado, ""))
                if sit.startswith("🚨") or est.startswith("🚨"):
                    return 0
                if sit.startswith("⚠️"):
                    return 1
                if sit.startswith("🔍"):
                    return 2
                if "SOLICITADO" in est:
                    return 3
                if "PROGRAMADO" in est:
                    return 4
                return 5
    
            df = df.copy()
            df["_Prio_Op"] = df.apply(_prio, axis=1)
            df = df.sort_values(
                by=["_Prio_Op", col_fecha, "SIAF"],
                ascending=[True, False, False],
                na_position="last"
            ).drop(columns=["_Prio_Op"])
            return df
    
    
        
        def parsear_fecha_excel_str(serie):
            def _conv_una_fec(x):
                if isinstance(x, (int, float)) and x > 20000:
                    return pd.to_datetime(x, unit="D", origin="1899-12-30")
                s = str(x if x is not None else "").strip()
                if re.match(r"^\d{4}-\d{2}-\d{2}", s):
                    return pd.to_datetime(s, dayfirst=False, errors="coerce")
                return pd.to_datetime(s, dayfirst=True, errors="coerce")
            return serie.apply(_conv_una_fec)

    
        def formatear_mes_anio_gasto(serie_mes, serie_fecha_respaldo=None):
            def _conv(val, fec_dt):
                anio_str = str(fec_dt.year) if pd.notna(fec_dt) else str(datetime.now().year)
                s = str(val).strip()
                if s.endswith(".0"):
                    s = s[:-2]
                if s.isdigit() and 1 <= int(s) <= 12:
                    return f"{int(s):02d}/{anio_str}"
                if pd.notna(fec_dt):
                    return fec_dt.strftime("%m/%Y")
                return s if s and s.lower() not in ["nan", "none", "sin mes"] else "Sin mes"
    
            if serie_fecha_respaldo is not None:
                return pd.Series([_conv(v, f) for v, f in zip(serie_mes, serie_fecha_respaldo)], index=serie_mes.index)
            return serie_mes.apply(lambda v: _conv(v, pd.NaT))
    
        

        def _esc_attr_sigla(txt):
            return (
                str(txt or "")
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace('"', "&quot;")
                .replace("'", "&#39;")
            )

        def _fmt_ubic_sigla(area_val, pers_val=""):
            raw_a = str(area_val or "").strip()
            if raw_a.lower() in ("nan", "none"):
                raw_a = ""
            partes = re.split(r"\s*-\s*", raw_a, maxsplit=1) if raw_a else []
            sig = partes[0].strip() if partes else ""
            desc = partes[1].strip() if len(partes) > 1 else ""
            per = str(pers_val or "").strip()
            if per.lower() in ("nan", "none"):
                per = ""

            if sig and desc:
                sig_html = (
                    f"<span class='sigla-tip' tabindex='0' data-tip='{_esc_attr_sigla(desc)}'>"
                    f"{_esc_attr_sigla(sig)}</span>"
                )
            else:
                sig_html = _esc_attr_sigla(sig)

            per_html = _esc_attr_sigla(per)
            if sig_html and per_html:
                return f"{sig_html} ({per_html})"
            return sig_html or per_html

        mapa_info_siged_all = {}
        if not df_siged.empty and "Número de registro" in df_siged.columns:
            for _, rs in df_siged.iterrows():
                cod_s = str(rs.get("Número de registro", "")).strip().upper()
                mapa_info_siged_all[cod_s] = {
                    "Area": str(rs.get("Área", "")).strip().upper(),
                    "Obs": str(rs.get("Observación", "")).strip(),
                    "Ubic": _fmt_ubic_sigla(rs.get("Ubicación Área", ""), rs.get("Ubicación Persona", ""))
                }

        df_ua_full = leer_hoja_segura("UA_Vuelos")
        mapa_ua_full = {}
        if not df_ua_full.empty and "Número de registro" in df_ua_full.columns:
            for _, rua in df_ua_full.iterrows():
                cod_u = str(rua.get("Número de registro", "")).strip().upper()
                mapa_ua_full[cod_u] = {
                    "Asunto": str(rua.get("Asunto", "")).strip(),
                    "Ubic": _fmt_ubic_sigla(rua.get("Ubicación Área", ""), rua.get("Ubicación Persona", ""))
                }


    
        def resolver_direccion_fila(row, prioridad_cols):
            # 1. Si algún expediente vinculado en SIGED tiene explícitamente SDEM o SRT, respetarlo
            for col_e in prioridad_cols:
                cod = str(row.get(col_e, "")).strip().upper()
                if cod in mapa_info_siged_all and mapa_info_siged_all[cod]["Area"] in ["SDEM", "SRT"]:
                    return mapa_info_siged_all[cod]["Area"]
            # 2. Regla presupuestal por Programa: APNOP = SDEM, PNSU = SRT
            prog = str(row.get("Programa", "")).strip().upper()
            if "APNOP" in prog:
                return "SDEM"
            if "PNSU" in prog or "082" in prog:
                return "SRT"
            # 3. Respaldo por área de creación en SIGED
            for col_e in prioridad_cols:
                cod = str(row.get(col_e, "")).strip().upper()
                if cod in mapa_info_siged_all and mapa_info_siged_all[cod]["Area"] in ["DRE", "UA"]:
                    return mapa_info_siged_all[cod]["Area"]
            return "DRE"
    
    
        
        if t_cuadre is not None:
            if df_gasto is None or df_gasto.empty:
                st.info("Carga o sincroniza la hoja GASTO para visualizar el Cuadre Mensual.")
            else:
                df_cg = df_gasto.copy()
                for cn in ["Importe.Devengue", "Monto.Dev.", "Monto.Por.Devengar", "Importe.Rendición", "Monto.Devuelto", "Monto.Pag.T6"]:
                    if cn not in df_cg.columns:
                        df_cg[cn] = 0.0
                    df_cg[cn] = pd.to_numeric(df_cg[cn], errors="coerce").fillna(0.0)
    
                mask_d0 = df_cg["Importe.Devengue"].abs() <= 0.001
                df_cg.loc[mask_d0, "Importe.Devengue"] = df_cg.loc[mask_d0, "Monto.Dev."] + df_cg.loc[mask_d0, "Monto.Por.Devengar"]
    
                for ct in ["Programa", "Fuente", "GASTO", "RENDICIÓN", "Mes.Devengue", "Mes.Proceso", "Genérica", "Persona", "SIAF", "OS", "Exp.Solicitud", "Exp.Devengado", "Exp.Rendición"]:
                    if ct not in df_cg.columns:
                        df_cg[ct] = ""
                    df_cg[ct] = df_cg[ct].fillna("").astype(str).str.strip()
    
                df_cg["Dirección"] = df_cg.apply(lambda r: resolver_direccion_fila(r, ["Exp.Devengado", "Exp.Solicitud"]), axis=1)
    
                c_q1, c_q2, c_q3 = st.columns([1.0, 1.0, 1.2])
                with c_q1:
                    sel_dir_q = st.selectbox("Dirección", ["Todas", "SRT", "SDEM", "DRE"], key="cuadre_dir")
                with c_q2:
                    sel_fue_q = st.selectbox("Fuente", ["Todas", "RO", "RDR"], key="cuadre_fue")
                with c_q3:
                    gens_q = ["Todas"] + sorted([g for g in df_cg["Genérica"].unique() if g and g.lower() not in ["nan", "none"]])
                    sel_gen_q = st.selectbox("Genérica / Rubro", gens_q, key="cuadre_gen")
    
                if sel_dir_q != "Todas":
                    df_cg = df_cg[df_cg["Dirección"] == sel_dir_q]
                if sel_fue_q != "Todas":
                    df_cg = df_cg[df_cg["Fuente"].str.upper() == sel_fue_q]
                if sel_gen_q != "Todas":
                    df_cg = df_cg[df_cg["Genérica"] == sel_gen_q]
    
                orden_meses_nom = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Setiembre", "Octubre", "Noviembre", "Diciembre"]
                mapa_num_mes = {f"{i:02d}": nom for i, nom in enumerate(orden_meses_nom, 1)}
                mapa_num_mes.update({str(i): nom for i, nom in enumerate(orden_meses_nom, 1)})
                mapa_num_mes.update({nom.lower(): nom for nom in orden_meses_nom})
    
                def _normalizar_mes_nombre(val_m, val_f):
                    s = str(val_m or "").strip()
                    if s.endswith(".0"):
                        s = s[:-2]
                    if "/" in s:
                        p0 = s.split("/")[0].strip()
                        if p0 in mapa_num_mes:
                            return mapa_num_mes[p0]
                    if s.lower() in mapa_num_mes:
                        return mapa_num_mes[s.lower()]
                    dt_f = parsear_fecha_excel_str(pd.Series([val_f])).iloc[0]
                    if pd.notna(dt_f):
                        return orden_meses_nom[dt_f.month - 1]
                    return "Sin mes"
    
                df_cg["_Mes_Dev_Nom"] = [_normalizar_mes_nombre(m, f) for m, f in zip(df_cg["Mes.Devengue"], df_cg.get("Fecha.Devengue", pd.Series("", index=df_cg.index)))]
                df_cg["_Mes_Proc_Nom"] = [_normalizar_mes_nombre(m, f) for m, f in zip(df_cg["Mes.Proceso"], df_cg.get("Fecha.Proceso", pd.Series("", index=df_cg.index)))]
    
                # Base MEF Mensual (2.3) para comparar ejecución real mes a mes
                df_mef_c = df_mens.copy() if not df_mens.empty else pd.DataFrame()
                if not df_mef_c.empty:
                    df_mef_c = df_mef_c[df_mef_c["Generica"].astype(str).str.startswith("2.3")]
                    if sel_dir_q in ["SRT", "SDEM"]:
                        df_mef_c = df_mef_c[df_mef_c["Unidad"] == sel_dir_q]
                    if sel_fue_q != "Todas":
                        df_mef_c = df_mef_c[df_mef_c["Fuente"] == sel_fue_q]
    
                filas_cuadre = []
                for mes_n in orden_meses_nom:
                    sub_d = df_cg[df_cg["_Mes_Dev_Nom"] == mes_n]
                    sub_r = df_cg[df_cg["_Mes_Proc_Nom"] == mes_n]
    
                    dev_ejec = sub_d[sub_d["GASTO"].str.upper() == "DEVENGADO"]["Importe.Devengue"].sum()
                    dev_proy = sub_d[sub_d["GASTO"].str.upper() != "DEVENGADO"]["Importe.Devengue"].sum()
    
                    rend_pag = sub_r[sub_r["RENDICIÓN"].str.upper().str.contains("PAGAD", na=False)]["Importe.Rendición"].sum()
                    rend_por_pag = sub_r[~sub_r["RENDICIÓN"].str.upper().str.contains("PAGAD", na=False)]["Importe.Rendición"].sum()
    
                    neto_ejec_gasto = dev_ejec + rend_pag
                    proy_total_gasto = neto_ejec_gasto + dev_proy + rend_por_pag
                    mef_dev_mes = df_mef_c[df_mef_c["Mes"] == mes_n]["Devengado"].sum() if not df_mef_c.empty else 0.0
                    dif_mef = neto_ejec_gasto - mef_dev_mes
    
                    filas_cuadre.append({
                        "Mes": mes_n,
                        "Devengado (GASTO)": dev_ejec,
                        "Por Devengar (Proy.)": dev_proy,
                        "Rend. Pagadas (T6)": rend_pag,
                        "Rend. Por Pagar (Proy.)": rend_por_pag,
                        "Neto Ejecutado GASTO": neto_ejec_gasto,
                        "Proyectado Cierre GASTO": proy_total_gasto,
                        "Devengado MEF (2.3)": mef_dev_mes,
                        "Dif. (GASTO - MEF)": dif_mef
                    })
    
                df_tab_c = pd.DataFrame(filas_cuadre)
                tot_c_row = {"Mes": "TOTAL ANUAL"}
                for col_num_c in df_tab_c.columns[1:]:
                    tot_c_row[col_num_c] = df_tab_c[col_num_c].sum()
                df_tab_c = pd.concat([df_tab_c, pd.DataFrame([tot_c_row])], ignore_index=True)
    
                def _fmt_c_cero(v, signo=False):
                    val = float(v)
                    if abs(val) < 0.005:
                        return ""
                    return f"{val:+,.2f}" if signo else f"{val:,.2f}"
    
                def _estilo_fila_cuadre(row):
                    if str(row["Mes"]) == "TOTAL ANUAL":
                        return ["background-color: #DBEAFE; color: #1E3A8A; font-weight: 800; border-top: 2px solid #93C5FD;"] * len(row)
                    return [""] * len(row)
    
                cols_mon_c = ["Devengado (GASTO)", "Por Devengar (Proy.)", "Rend. Pagadas (T6)", "Rend. Por Pagar (Proy.)", "Neto Ejecutado GASTO", "Proyectado Cierre GASTO", "Devengado MEF (2.3)"]
                fmt_cuadre = {c: (lambda x: _fmt_c_cero(x, False)) for c in cols_mon_c}
                fmt_cuadre["Dif. (GASTO - MEF)"] = lambda x: _fmt_c_cero(x, True)
    
                styler_cuadre = (
                    df_tab_c.style
                    .format(fmt_cuadre)
                    .map(lambda v: "color: #DC2626; font-weight: 700;" if float(v) < -0.005 else "", subset=["Rend. Pagadas (T6)", "Rend. Por Pagar (Proy.)"])
                    .map(lambda v: "color: #DC2626; font-weight: 800;" if abs(float(v)) >= 0.01 else "color: #059669;", subset=["Dif. (GASTO - MEF)"])
                    .apply(_estilo_fila_cuadre, axis=1)
                    .set_table_styles([
                        {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.82rem")]},
                        {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "9px 10px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap")]},
                        {"selector": "th:nth-child(n+2), td:nth-child(n+2)", "props": [("text-align", "right !important"), ("white-space", "nowrap"), ("font-weight", "600")]},
                        {"selector": "td", "props": [("padding", "7px 10px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)")]}
                    ])
                )
                st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18); margin-bottom: 14px;'>{styler_cuadre.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)
                # =================================================================
                # CRUCE AUTOMÁTICO SIAF POR SIAF: POWER BI OLAP vs GASTO
                # =================================================================
                df_pbi = leer_hoja_segura("SIAF_PowerBI")
                if not df_pbi.empty and "expediente" in df_pbi.columns:
                    df_p = df_pbi.copy()
                    df_p["SIAF_Norm"] = df_p["expediente"].fillna("").astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.lstrip("0")
                    df_p = df_p[df_p["SIAF_Norm"] != ""].copy()
    
                    for c_num_p in ["Suma de Compromiso", "Suma de Devengado"]:
                        if c_num_p not in df_p.columns:
                            df_p[c_num_p] = 0.0
                        df_p[c_num_p] = pd.to_numeric(df_p[c_num_p], errors="coerce").fillna(0.0)
    
                    def _dir_pbi(u_val):
                        u_up = str(u_val or "").upper()
                        if "APNOP" in u_up:
                            return "SDEM"
                        if "PP-082" in u_up or "082" in u_up:
                            return "SRT"
                        return "DRE"
    
                    df_p["Dirección_PBI"] = df_p["Unidad"].apply(_dir_pbi) if "Unidad" in df_p.columns else "DRE"
                    if sel_dir_q in ["SRT", "SDEM"]:
                        df_p = df_p[df_p["Dirección_PBI"] == sel_dir_q]
    
                    dt_pbi = parsear_fecha_excel_str(df_p["fechaProceso"]) if "fechaProceso" in df_p.columns else pd.Series(pd.NaT, index=df_p.index)
                    df_p["_DT_PBI"] = dt_pbi
                    df_p["_Fec_PBI"] = dt_pbi.dt.strftime("%d/%m/%Y").fillna("")
    
                    # Agrupar Power BI por SIAF
                    grp_pbi = df_p.groupby("SIAF_Norm", as_index=False).agg(
                        Unidad_PBI=("Dirección_PBI", "first"),
                        Sec_PBI=("sec", "first") if "sec" in df_p.columns else ("Dirección_PBI", "first"),
                        Ult_Fecha_PBI=("_Fec_PBI", "max"),
                        Glosa_PBI=("Glosa", "first") if "Glosa" in df_p.columns else ("SIAF_Norm", "first"),
                        Dev_Pos_PBI=("Suma de Devengado", lambda s: float(s[s > 0].sum())),
                        Dev_Neg_PBI=("Suma de Devengado", lambda s: float(s[s < 0].sum())),
                        Neto_Dev_PBI=("Suma de Devengado", "sum")
                    )
    
                    # Agrupar GASTO por SIAF (en el universo completo de df_gasto para evitar falsos "no hallados")
                    df_g_all = df_gasto.copy()
                    for cn_g in ["Importe.Devengue", "Monto.Dev.", "Monto.Por.Devengar", "Importe.Rendición"]:
                        if cn_g not in df_g_all.columns:
                            df_g_all[cn_g] = 0.0
                        df_g_all[cn_g] = pd.to_numeric(df_g_all[cn_g], errors="coerce").fillna(0.0)
                    m_g0 = df_g_all["Importe.Devengue"].abs() <= 0.001
                    df_g_all.loc[m_g0, "Importe.Devengue"] = df_g_all.loc[m_g0, "Monto.Dev."] + df_g_all.loc[m_g0, "Monto.Por.Devengar"]
    
                    df_g_all["SIAF_Norm"] = df_g_all["SIAF"].fillna("").astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.lstrip("0")
                    df_g_siaf = df_g_all[df_g_all["SIAF_Norm"] != ""].copy()
    
                    mapa_g_siaf = {}
                    for siaf_k, sub_gs in df_g_siaf.groupby("SIAF_Norm"):
                        dev_ej_g = float(sub_gs[sub_gs["GASTO"].fillna("").astype(str).str.upper() == "DEVENGADO"]["Importe.Devengue"].sum())
                        dev_pd_g = float(sub_gs[sub_gs["GASTO"].fillna("").astype(str).str.upper() != "DEVENGADO"]["Importe.Devengue"].sum())
                        rend_pg_g = float(sub_gs[sub_gs["RENDICIÓN"].fillna("").astype(str).str.upper().str.contains("PAGAD", na=False)]["Importe.Rendición"].sum())
                        rend_pp_g = float(sub_gs[~sub_gs["RENDICIÓN"].fillna("").astype(str).str.upper().str.contains("PAGAD", na=False)]["Importe.Rendición"].sum())
                        mapa_g_siaf[siaf_k] = {
                            "Persona": " / ".join(dict.fromkeys(x for x in sub_gs["Persona"].fillna("").astype(str).str.strip() if x)),
                            "Generica": " / ".join(dict.fromkeys(x for x in sub_gs["Genérica"].fillna("").astype(str).str.strip() if x)),
                            "OS": ", ".join(dict.fromkeys(x for x in sub_gs["OS"].fillna("").astype(str).str.strip() if x)),
                            "Exp_Dev": ", ".join(dict.fromkeys(x for x in sub_gs["Exp.Devengado"].fillna("").astype(str).str.strip() if x)),
                            "Exp_Sol": ", ".join(dict.fromkeys(x for x in sub_gs["Exp.Solicitud"].fillna("").astype(str).str.strip() if x)),
                            "Exp_Ren": ", ".join(dict.fromkeys(x for x in sub_gs["Exp.Rendición"].fillna("").astype(str).str.strip() if x)),
                            "Dev_Ej": dev_ej_g,
                            "Dev_Pd": dev_pd_g,
                            "Rend_Pg": rend_pg_g,
                            "Rend_Pp": rend_pp_g,
                            "Neto_G": dev_ej_g + rend_pg_g
                        }
    
                    hallazgos_siaf = []
                    siafs_vistos_pbi = set()
                    for _, rp in grp_pbi.iterrows():
                        sk = rp["SIAF_Norm"]
                        siafs_vistos_pbi.add(sk)
                        info_g = mapa_g_siaf.get(sk)
                        neto_pbi = float(rp["Neto_Dev_PBI"])
                        dev_pos_pbi = float(rp["Dev_Pos_PBI"])
                        dev_neg_pbi = float(rp["Dev_Neg_PBI"])
    
                        if info_g is None:
                            if abs(neto_pbi) >= 0.01:
                                hallazgos_siaf.append({
                                    "Diagnóstico": "🚨 SIAF en Power BI no hallado en GASTO",
                                    "Dirección": rp["Unidad_PBI"],
                                    "SIAF": sk,
                                    "Fecha PBI": rp["Ult_Fecha_PBI"],
                                    "Persona / Glosa": str(rp["Glosa_PBI"])[:45],
                                    "Genérica / OS": "",
                                    "Exp. SIGED": "",
                                    "Dev. Power BI": neto_pbi,
                                    "Neto GASTO": 0.0,
                                    "Diferencia": neto_pbi
                                })
                            continue
    
                        dif_s = round(neto_pbi - info_g["Neto_G"], 2)
                        if abs(dif_s) >= 0.01:
                            if dev_pos_pbi > info_g["Dev_Ej"] + 0.01 and info_g["Dev_Pd"] > 0.01:
                                diag = "🟡 Actualizar DEVENGADO en GASTO (sigue Por Devengar)"
                            elif dev_neg_pbi < info_g["Rend_Pg"] - 0.01 and info_g["Rend_Pp"] < -0.01:
                                diag = "🔴 Actualizar T6.Pagado en GASTO (sigue T6.Pendiente)"
                            elif dev_neg_pbi < info_g["Rend_Pg"] - 0.01:
                                diag = "🔴 Devolución T6 en Power BI sin registrar en GASTO"
                            else:
                                diag = "⚠️ Diferencia de monto entre Power BI y GASTO"
    
                            exp_vis_s = info_g["Exp_Ren"] if "T6" in diag and info_g["Exp_Ren"] else (info_g["Exp_Dev"] or info_g["Exp_Sol"])
                            hallazgos_siaf.append({
                                "Diagnóstico": diag,
                                "Dirección": rp["Unidad_PBI"],
                                "SIAF": sk,
                                "Fecha PBI": rp["Ult_Fecha_PBI"],
                                "Persona / Glosa": info_g["Persona"] or str(rp["Glosa_PBI"])[:45],
                                "Genérica / OS": f"{info_g['Generica']} ({info_g['OS']})".strip(" ()"),
                                "Exp. SIGED": exp_vis_s,
                                "Dev. Power BI": neto_pbi,
                                "Neto GASTO": info_g["Neto_G"],
                                "Diferencia": dif_s
                            })
    
                    st.markdown("##### 🔗 Conciliación Automática SIAF por SIAF (Power BI OLAP vs Hoja GASTO)")
                    if not hallazgos_siaf:
                        st.success("✅ ¡Conciliación perfecta al 100%! Todos los SIAF de Power BI cuadran al céntimo con tu hoja GASTO.")
                    else:
                        df_hs = pd.DataFrame(hallazgos_siaf).sort_values(by=["Diagnóstico", "SIAF"])
                        tot_hs = {c: "" for c in df_hs.columns}
                        tot_hs["Diagnóstico"] = f"TOTAL DIFERENCIAS ({len(df_hs)} SIAF)"
                        tot_hs["Dev. Power BI"] = df_hs["Dev. Power BI"].sum()
                        tot_hs["Neto GASTO"] = df_hs["Neto GASTO"].sum()
                        tot_hs["Diferencia"] = df_hs["Diferencia"].sum()
                        df_hs_show = pd.concat([df_hs, pd.DataFrame([tot_hs])], ignore_index=True)
    
                        st.warning(f"🎯 Se detectaron exactamente **{len(df_hs)} SIAF** que explican la diferencia contra Power BI (Neto: **S/ {df_hs['Diferencia'].sum():+,.2f}**):")
                        styler_hs = (
                            df_hs_show.style
                            .format({"Dev. Power BI": "{:,.2f}", "Neto GASTO": "{:,.2f}", "Diferencia": "{:+,.2f}"})
                            .apply(lambda r: ["background-color: #DBEAFE; color: #1E3A8A; font-weight: 800; border-top: 2px solid #93C5FD;"] * len(r) if str(r["Diagnóstico"]).startswith("TOTAL") else [""] * len(r), axis=1)
                            .map(lambda v: "color: #DC2626; font-weight: 800;" if float(v) < -0.005 else "color: #1D4ED8; font-weight: 800;", subset=["Diferencia"])
                            .set_table_styles([
                                {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.80rem")]},
                                {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "8px 9px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap")]},
                                {"selector": "th:nth-last-child(-n+3), td:nth-last-child(-n+3)", "props": [("text-align", "right !important"), ("white-space", "nowrap")]},
                                {"selector": "td", "props": [("padding", "6px 9px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)"), ("white-space", "nowrap")]},
                                {"selector": "td:nth-child(1), td:nth-child(5)", "props": [("white-space", "normal !important"), ("min-width", "180px"), ("max-width", "270px")]}
                            ])
                        )
                        st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18); margin-bottom: 14px;'>{styler_hs.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)
    
                # Desglose agrupado por etapa y estado documental para explicar diferencias vs MEF
                meses_con_dif = [r["Mes"] for r in filas_cuadre if abs(r["Dif. (GASTO - MEF)"]) >= 0.01]
                if meses_con_dif:
                    st.markdown("##### 🔍 Desglose Completo de Partidas Abiertas por Etapa (Conciliación GASTO vs MEF)")
                    c_md1, c_md2 = st.columns([1.15, 2.85])
                    with c_md1:
                        mes_aud_sel = st.selectbox("Mes con diferencia a auditar", ["Todos los meses con diferencia"] + meses_con_dif, key="cuadre_mes_aud")
                    meses_eval = meses_con_dif if mes_aud_sel == "Todos los meses con diferencia" else [mes_aud_sel]
    
                    if not df_mef_c.empty:
                        df_mef_sub = df_mef_c[df_mef_c["Mes"].isin(meses_eval)].copy()
                        if not df_mef_sub.empty:
                            grp_esp_mef = df_mef_sub.groupby(["Mes", "Unidad", "Fuente", "EspecificaCompleta"], as_index=False)["Devengado"].sum()
                            grp_esp_mef = grp_esp_mef[grp_esp_mef["Devengado"].abs() >= 0.01].rename(columns={"EspecificaCompleta": "Específica MEF", "Devengado": "Devengado MEF S/"})
                            if not grp_esp_mef.empty:
                                with st.expander(f"📐 Ver desglose por Específica MEF en {', '.join(meses_eval)} (S/ {grp_esp_mef['Devengado MEF S/'].sum():,.2f})", expanded=False):
                                    styler_em = (
                                        grp_esp_mef.style
                                        .format({"Devengado MEF S/": "{:,.2f}"})
                                        .set_table_styles([
                                            {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.80rem")]},
                                            {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "7px 9px")]},
                                            {"selector": "th:last-child, td:last-child", "props": [("text-align", "right !important")]},
                                            {"selector": "td", "props": [("padding", "6px 9px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)")]}
                                        ])
                                    )
                                    st.markdown(f"<div style='overflow-x: auto; border-radius: 10px; border: 1px solid rgba(128,128,128,0.18);'>{styler_em.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)
    
                    filas_exp_dif = []
                    for _, rx in df_cg.iterrows():
                        est_d_x = str(rx.get("GASTO", "")).strip().upper()
                        est_r_x = str(rx.get("RENDICIÓN", "")).strip().upper()
                        imp_d_x = float(rx.get("Importe.Devengue", 0.0))
                        imp_r_x = float(rx.get("Importe.Rendición", 0.0))
                        mes_d_x = rx["_Mes_Dev_Nom"]
                        mes_r_x = rx["_Mes_Proc_Nom"]
    
                        siaf_x = str(rx.get("SIAF", "")).strip()
                        if siaf_x.endswith(".0"):
                            siaf_x = siaf_x[:-2]
    
                        exp_dev_x = str(rx.get("Exp.Devengado", "")).strip().upper()
                        exp_sol_x = str(rx.get("Exp.Solicitud", "")).strip().upper()
                        exp_ren_x = str(rx.get("Exp.Rendición", "")).strip().upper()
    
                        dt_dev_x = parsear_fecha_excel_str(pd.Series([rx.get("Fecha.Devengue", "")])).iloc[0]
                        fec_dev_str = dt_dev_x.strftime("%d/%m/%Y") if pd.notna(dt_dev_x) else ""
    
                        dt_proc_x = parsear_fecha_excel_str(pd.Series([rx.get("Fecha.Proceso", "")])).iloc[0]
                        fec_proc_str = dt_proc_x.strftime("%d/%m/%Y") if pd.notna(dt_proc_x) else ""
    
                        # Bloque Devengues Por Confirmar (Grupo 1 con Exp SIGED vs Grupo 2 sin Exp SIGED)
                        if mes_d_x in meses_eval and est_d_x != "DEVENGADO" and abs(imp_d_x) > 0.005:
                            exp_d_ok = exp_dev_x if exp_dev_x.startswith("202") else (exp_sol_x if exp_sol_x.startswith("202") else "")
                            if exp_d_ok:
                                ord_g, nom_g = 1, "1. 🟡 Devengues con Exp. SIGED (Por confirmar en GASTO)"
                                exp_vis = exp_d_ok
                            else:
                                ord_g, nom_g = 2, "2. ⚪ Devengues Proyectados (Aún sin Exp. SIGED)"
                                exp_vis = exp_dev_x or exp_sol_x or "Sin expediente"
                            filas_exp_dif.append({
                                "_Orden": ord_g,
                                "_Grupo": nom_g,
                                "Mes": mes_d_x,
                                "Dirección": rx["Dirección"],
                                "Fuente": rx["Fuente"],
                                "SIAF": siaf_x,
                                "OS / Doc": rx["OS"] or rx.get("SIGA", ""),
                                "Persona / Proveedor": rx["Persona"],
                                "Genérica": rx["Genérica"],
                                "Exp. SIGED / Estado": exp_vis,
                                "Fecha Proy.": fec_dev_str,
                                "Monto S/": imp_d_x
                            })
    
                        # Bloque Rendiciones Por Pagar (Grupo 3 con Exp.Rendición SIGED vs Grupo 4 proyectadas sin Exp)
                        if mes_r_x in meses_eval and ("PAGAD" not in est_r_x) and abs(imp_r_x) > 0.005:
                            if exp_ren_x.startswith("202"):
                                ord_g, nom_g = 3, "3. 🔴 Rendiciones T6 con Exp. SIGED (Por pagar T6)"
                                exp_vis = exp_ren_x
                            else:
                                ord_g, nom_g = 4, "4. 🟠 Rendiciones T6 Proyectadas (Sin Exp. Rendición aún)"
                                exp_vis = exp_ren_x or exp_dev_x or "Pendiente de rendición"
                            filas_exp_dif.append({
                                "_Orden": ord_g,
                                "_Grupo": nom_g,
                                "Mes": mes_r_x,
                                "Dirección": rx["Dirección"],
                                "Fuente": rx["Fuente"],
                                "SIAF": siaf_x,
                                "OS / Doc": rx["OS"] or rx.get("SIGA", ""),
                                "Persona / Proveedor": rx["Persona"],
                                "Genérica": rx["Genérica"],
                                "Exp. SIGED / Estado": exp_vis,
                                "Fecha Proy.": fec_proc_str,
                                "Monto S/": imp_r_x
                            })
                    if filas_exp_dif:
                        df_ed = pd.DataFrame(filas_exp_dif).sort_values(by=["_Orden", "Mes", "SIAF"], ascending=[True, True, True])
                        cols_vis_ed = ["Mes", "Dirección", "Fuente", "SIAF", "OS / Doc", "Persona / Proveedor", "Genérica", "Exp. SIGED / Estado", "Fecha Proy.", "Monto S/"]
    
                        filas_con_subtot = []
                        for (ord_k, grp_nom), sub_g in df_ed.groupby(["_Orden", "_Grupo"], sort=True):
                            cab = {c: "" for c in cols_vis_ed}
                            cab["Mes"] = f"{grp_nom} — {len(sub_g)} reg."
                            cab["Monto S/"] = sub_g["Monto S/"].sum()
                            cab["_TipoFila"] = "SUBGRUPO"
                            filas_con_subtot.append(cab)
    
                            for _, r_it in sub_g.iterrows():
                                d_it = {c: r_it[c] for c in cols_vis_ed}
                                d_it["_TipoFila"] = "ITEM"
                                filas_con_subtot.append(d_it)
    
                        tot_ed = {c: "" for c in cols_vis_ed}
                        tot_ed["Mes"] = "TOTAL GENERAL PROYECTADO (Cuadra con Por Devengar + Rend. Por Pagar)"
                        tot_ed["Monto S/"] = df_ed["Monto S/"].sum()
                        tot_ed["_TipoFila"] = "TOTAL"
                        filas_con_subtot.append(tot_ed)
    
                        df_ed_show = pd.DataFrame(filas_con_subtot)
                        tipos_fila_ed = df_ed_show["_TipoFila"].tolist()
                        df_ed_render = df_ed_show[cols_vis_ed].copy()
    
                        def _estilo_filas_ed(row):
                            tf = tipos_fila_ed[row.name]
                            if tf == "TOTAL":
                                return ["background-color: #DBEAFE; color: #1E3A8A; font-weight: 800; border-top: 2px solid #93C5FD;"] * len(row)
                            if tf == "SUBGRUPO":
                                return ["background-color: #F1F5F9; color: #0F172A; font-weight: 800; border-top: 1px solid #CBD5E1;"] * len(row)
                            return [""] * len(row)
    
                        styler_ed = (
                            df_ed_render.style
                            .format({"Monto S/": "{:+,.2f}"})
                            .apply(_estilo_filas_ed, axis=1)
                            .map(lambda v: "color: #DC2626; font-weight: 700;" if float(v) < -0.005 else "color: #D97706; font-weight: 700;", subset=["Monto S/"])
                            .set_table_styles([
                                {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.80rem")]},
                                {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "8px 9px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap")]},
                                {"selector": "th:last-child, td:last-child", "props": [("text-align", "right !important"), ("white-space", "nowrap")]},
                                {"selector": "td", "props": [("padding", "6px 9px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)"), ("white-space", "nowrap")]},
                                {"selector": "td:nth-child(6)", "props": [("white-space", "normal !important"), ("min-width", "160px"), ("max-width", "260px")]}
                            ])
                        )
                        with c_md2:
                            st.caption(f"Mostrando **{len(df_ed)}** partidas abiertas agrupadas en 4 subgrupos dentro de **{', '.join(meses_eval)}**:")
                        st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18); margin-bottom: 14px;'>{styler_ed.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)
    
    
                # Alertas de inconsistencias en GASTO que impiden el cuadre
                incons_list = []
                for idx_i, ri in df_cg.iterrows():
                    alertas_fila = []
                    imp_d = float(ri["Importe.Devengue"])
                    imp_r = float(ri["Importe.Rendición"])
                    if abs(imp_d) > 0.005 and ri["_Mes_Dev_Nom"] == "Sin mes":
                        alertas_fila.append("Tiene Importe.Devengue pero falta Mes/Fecha.Devengue")
                    if abs(imp_r) > 0.005 and ri["_Mes_Proc_Nom"] == "Sin mes":
                        alertas_fila.append("Tiene Importe.Rendición pero falta Mes/Fecha.Proceso")
                    if imp_r > 0.005:
                        alertas_fila.append(f"Importe.Rendición positivo ({imp_r:,.2f}) — debe ser negativo")
                    if alertas_fila:
                        incons_list.append({
                            "SIAF": ri["SIAF"],
                            "OS": ri["OS"],
                            "Persona": ri["Persona"],
                            "Genérica": ri["Genérica"],
                            "Exp. Devengado": ri["Exp.Devengado"],
                            "Exp. Rendición": ri["Exp.Rendición"],
                            "Alerta de Cuadre": " | ".join(alertas_fila)
                        })
    
                if incons_list:
                    st.warning(f"⚠️ Se detectaron **{len(incons_list)}** filas en GASTO con datos incompletos que afectan el cuadre mensual:")
                    df_inc_show = pd.DataFrame(incons_list)
                    st.dataframe(df_inc_show, use_container_width=True, hide_index=True)
                else:
                    st.success("✅ Cero inconsistencias de fechas o signos en los registros filtrados de GASTO.")
    
        if t_ejec2 is not None:
            if df_gasto is None or df_gasto.empty:
                st.info("Carga o sincroniza la hoja GASTO para generar Ejecucion2.")
            else:
                meses_abr_e2 = {
                    1: "Ene", 2: "Feb", 3: "Mar", 4: "Abr", 5: "May", 6: "Jun",
                    7: "Jul", 8: "Ago", 9: "Set", 10: "Oct", 11: "Nov", 12: "Dic"
                }

                def _prep_rama_e2(df_in, mapa_ren):
                    d = df_in.copy()
                    for col_orig, col_dest in mapa_ren.items():
                        d[col_dest] = d[col_orig] if col_orig in d.columns else None
                    return d

                df_dev_e2 = _prep_rama_e2(df_gasto, {
                    "GASTO": "ESTADO",
                    "Mes.Devengue": "MES",
                    "Fecha.Devengue": "FECHA",
                    "Importe.Devengue": "IMPORTE",
                    "Exp.Solicitud": "SIGED.DE.INICIO",
                    "Exp.Devengado": "SIGED.DE.DEVENGADO"
                })
                df_ren_e2 = _prep_rama_e2(df_gasto, {
                    "RENDICIÓN": "ESTADO",
                    "Mes.Proceso": "MES",
                    "Fecha.Proceso": "FECHA",
                    "Importe.Rendición": "IMPORTE",
                    "Exp.Devengado": "SIGED.DE.INICIO",
                    "Exp.Rendición": "SIGED.DE.DEVENGADO"
                })
                df_ej = pd.concat([df_ren_e2, df_dev_e2], ignore_index=True)

                def _est_gral_e2(v):
                    s = str(v or "").strip().upper()
                    if s in ("DEVENGADO", "RENDICIONES PAGADAS"):
                        return "DEVENGADO"
                    if s in ("POR DEVENGAR", "RENDICIONES POR PAGAR"):
                        return "POR DEVENGAR"
                    return None

                df_ej["ESTADO.GENERAL"] = df_ej["ESTADO"].apply(_est_gral_e2)
                df_ej["_DT_FECHA"] = parsear_fecha_excel_str(df_ej["FECHA"])
                s_mes_num_e2 = pd.to_numeric(
                    df_ej["MES"].fillna("").astype(str).str.strip().str.split("/").str[0],
                    errors="coerce"
                )
                df_ej["FECHA (mes)"] = (
                    df_ej["_DT_FECHA"].dt.month
                    .fillna(s_mes_num_e2)
                    .map(meses_abr_e2)
                    .fillna("(en blanco)")
                )

                df_ej["IMPORTE"] = pd.to_numeric(df_ej["IMPORTE"], errors="coerce").fillna(0.0)
                df_ej["Monto.Dev."] = pd.to_numeric(df_ej.get("Monto.Dev.", 0.0), errors="coerce").fillna(0.0)

                def _siged_clave_e2(row):
                    dev_s = str(row.get("SIGED.DE.DEVENGADO") or "").strip()
                    ini_s = str(row.get("SIGED.DE.INICIO") or "").strip()
                    if dev_s.startswith(f"{anio_activo}-"):
                        return dev_s
                    if ini_s.startswith(f"{anio_activo}-"):
                        return ini_s
                    return "No.Aplica"

                df_ej["SIGED.CLAVE"] = df_ej.apply(_siged_clave_e2, axis=1)

                es_vuelo_dev = (
                    df_ej.get("Genérica", pd.Series("", index=df_ej.index)).fillna("").astype(str).str.strip().str.lower().eq("vuelos")
                    & df_ej["SIGED.DE.DEVENGADO"].fillna("").astype(str).str.strip().str.startswith(f"{anio_activo}-")
                )
                df_sin_vdev = df_ej[~es_vuelo_dev].copy()
                df_solo_vdev = df_ej[es_vuelo_dev].copy()

                cols_sig_src = [
                    "Número de registro", "Asunto", "Fecha de creación",
                    "Ubicación Persona", "Ubicación Área", "Observación", "Fecha de asignación"
                ]

                def _cruzar_siged_e2(df_part, df_ref):
                    if df_part.empty:
                        return df_part
                    if df_ref is None or df_ref.empty or "Número de registro" not in df_ref.columns:
                        for cs in cols_sig_src:
                            df_part[f"SIGED.{cs}"] = ""
                        return df_part
                    ref_u = df_ref.drop_duplicates("Número de registro").copy()
                    for cs in cols_sig_src:
                        if cs not in ref_u.columns:
                            ref_u[cs] = ""
                    ref_u = ref_u[cols_sig_src].rename(columns={cs: f"SIGED.{cs}" for cs in cols_sig_src})
                    return df_part.merge(ref_u, left_on="SIGED.CLAVE", right_on="SIGED.Número de registro", how="left")

                df_sunass_e2 = leer_hoja_segura("SUNASS")
                if df_sunass_e2.empty:
                    df_sunass_e2 = df_siged
                df_ejec2 = pd.concat([
                    _cruzar_siged_e2(df_sin_vdev, df_siged),
                    _cruzar_siged_e2(df_solo_vdev, df_sunass_e2)
                ], ignore_index=True)

                orden_m_e2 = [meses_abr_e2[i] for i in range(1, 13)]
                meses_disp_e2 = [m for m in orden_m_e2 if m in df_ejec2["FECHA (mes)"].unique()]
                if "(en blanco)" in df_ejec2["FECHA (mes)"].unique():
                    meses_disp_e2.append("(en blanco)")

                gens_e2_disp = sorted([
                    str(g).strip() for g in df_ejec2.get("Genérica", pd.Series("", index=df_ejec2.index)).dropna().unique()
                    if str(g).strip() and str(g).strip().lower() not in ("nan", "none", "0")
                ])
                fe1, fe2 = st.columns([1.0, 1.3])
                with fe1:
                    sel_mes_e2 = st.selectbox("FECHA (mes)", ["Todos"] + meses_disp_e2, index=0, key="e2_mes_sel")
                with fe2:
                    sel_gen_e2 = st.selectbox("Genérica", ["Todas (con practicantes)", "Sin practicantes"] + gens_e2_disp, index=1, key="e2_gen_sel")

                def _filtrar_gen_td(df_in, opt_g):
                    if df_in is None or df_in.empty or opt_g == "Todas (con practicantes)":
                        return df_in
                    s_g = df_in.get("Genérica", pd.Series("", index=df_in.index)).fillna("").astype(str).str.strip()
                    if opt_g == "Sin practicantes":
                        return df_in[~s_g.str.lower().str.contains("practic", na=False)].copy()
                    return df_in[s_g == opt_g].copy()

                df_e2_f = _filtrar_gen_td(
                    df_ejec2[df_ejec2["ESTADO.GENERAL"].notna() & (df_ejec2["IMPORTE"].abs() >= 0.01)].copy(),
                    sel_gen_e2
                )

                if sel_mes_e2 != "Todos":
                    df_e2_f = df_e2_f[df_e2_f["FECHA (mes)"] == sel_mes_e2].copy()

                s_est_orig_e2 = df_e2_f["ESTADO"].fillna("").astype(str).str.strip().str.upper()
                m_e2_dev_proy = float(df_e2_f[s_est_orig_e2.isin(["DEVENGADO", "POR DEVENGAR"])]["IMPORTE"].sum())
                m_e2_rend_proy = float(df_e2_f[s_est_orig_e2.isin(["RENDICIONES PAGADAS", "RENDICIONES POR PAGAR"])]["IMPORTE"].sum())
                m_e2_neto_proy = m_e2_dev_proy + m_e2_rend_proy

                ke1, ke2, ke3 = st.columns(3)
                ke1.metric("🟢 Devengado Proyectado", f"S/ {m_e2_dev_proy:,.2f}", "Devengado + Por Devengar", delta_color="off")
                ke2.metric("🔵 Rendiciones Proyectadas", f"S/ {m_e2_rend_proy:,.2f}", "Pagadas + Por Pagar", delta_color="off")
                ke3.metric("⚖️ Devengado Neto Proyectado", f"S/ {m_e2_neto_proy:,.2f}")

    
                if df_e2_f.empty:
                    st.info("No hay movimientos en Ejecucion2 para el mes seleccionado.")
                else:
                    def _fmt_f_e2(s_col, con_hora=False):
                        dt_s = parsear_fecha_excel_str(s_col)
                        fmt_str = "%d/%m/%Y %H:%M:%S" if con_hora else "%d/%m/%Y"
                        return dt_s.dt.strftime(fmt_str).fillna(
                            s_col.fillna("").astype(str).str.strip().replace({"": "(en blanco)", "nan": "(en blanco)", "None": "(en blanco)"})
                        )

                    dt_screa = parsear_fecha_excel_str(df_e2_f["SIGED.Fecha de creación"])
                    df_e2_f["FECHA"] = _fmt_f_e2(df_e2_f["FECHA"])
                    df_e2_f["Fecha.Inicio"] = _fmt_f_e2(df_e2_f.get("Fecha.Inicio", pd.Series("", index=df_e2_f.index)))
                    df_e2_f["Fecha.Fin"] = _fmt_f_e2(df_e2_f.get("Fecha.Fin", pd.Series("", index=df_e2_f.index)))
                    for c_f_dmy in ["FECHA", "Fecha.Inicio", "Fecha.Fin"]:
                        dt_tmp_e2 = parsear_fecha_excel_str(df_e2_f[c_f_dmy])
                        df_e2_f[c_f_dmy] = dt_tmp_e2.dt.strftime("%d/%m/%Y").fillna(df_e2_f[c_f_dmy])
                    df_e2_f["SIGED.Fecha de asignación"] = _fmt_f_e2(df_e2_f["SIGED.Fecha de asignación"], con_hora=True)

                    df_e2_f["SIGED.Ubicación"] = [
                        _fmt_ubic_sigla(a, p)
                        for a, p in zip(df_e2_f["SIGED.Ubicación Área"], df_e2_f["SIGED.Ubicación Persona"])
                    ]


                    cols_fila_e2 = [
                        "Programa", "FECHA", "Genérica", "ESTADO", "Actividad",
                        "Fecha.Inicio", "Fecha.Fin", "Alcance", "Persona", "SIGA",
                        "SIAF", "CCP", "OS", "SIGED.CLAVE", "SIGED.DE.INICIO",
                        "SIGED.Ubicación",
                        "SIGED.Fecha de asignación", "SIGED.Observación"
                    ]

                    for cf in cols_fila_e2:
                        if cf not in df_e2_f.columns:
                            df_e2_f[cf] = "(en blanco)"
                        else:
                            df_e2_f[cf] = df_e2_f[cf].fillna("").astype(str).str.strip().str.replace(r"\.0$", "", regex=True).replace({"": "(en blanco)", "nan": "(en blanco)", "None": "(en blanco)"})

                    piv_e2 = df_e2_f.pivot_table(
                        index=cols_fila_e2,
                        columns="ESTADO.GENERAL",
                        values="IMPORTE",
                        aggfunc="sum",
                        fill_value=0.0
                    ).reset_index()

                    cols_est_e2 = [c for c in ["DEVENGADO", "POR DEVENGAR"] if c in piv_e2.columns]
                    piv_e2["Total general"] = piv_e2[cols_est_e2].sum(axis=1)
                    piv_e2["_Ord_Fecha"] = pd.to_datetime(piv_e2["FECHA"], format="%d/%m/%Y", errors="coerce")
                    piv_e2 = piv_e2.sort_values(
                        by=["Programa", "_Ord_Fecha", "Genérica", "ESTADO", "Persona"],
                        ascending=[True, False, True, True, True],
                        na_position="last"
                    ).drop(columns=["_Ord_Fecha"]).reset_index(drop=True)

                    def _limp_celda_e2(val):
                        return re.sub(
                            r"(?<=[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9])\.(?=[A-Za-zÁÉÍÓÚÜÑáéíóúüñ])",
                            " ",
                            str(val or "").replace("No.Aplica", "No Aplica")
                        )
                    piv_e2["Periodo"] = piv_e2.apply(
                        lambda r: f"<i>{_limp_celda_e2(r['Fecha.Inicio'])}</i> al <i>{_limp_celda_e2(r['Fecha.Fin'])}</i>",
                        axis=1
                    )
                    piv_e2["Códigos"] = piv_e2.apply(
                        lambda r: (
                            f"<b>SIGA:</b> <i>{_limp_celda_e2(r['SIGA'])}</i> · <b>CCP:</b> <i>{_limp_celda_e2(r['CCP'])}</i><br>"
                            f"<b>SIAF:</b> <i>{_limp_celda_e2(r['SIAF'])}</i> · <b>OS:</b> <i>{_limp_celda_e2(r['OS'])}</i>"
                        ),
                        axis=1
                    )
                    piv_e2["SIGED"] = piv_e2.apply(
                        lambda r: (
                            f"{_limp_celda_e2(r['SIGED.CLAVE'])}<br>"
                            f"<span style='font-style:italic; font-size:0.72rem; opacity:0.68;'>"
                            f"(Inicio: {_limp_celda_e2(r['SIGED.DE.INICIO'])})</span>"
                        ),
                        axis=1
                    )


                    cols_vis_e2 = [
                        "Programa", "FECHA", "Genérica", "ESTADO", "Actividad",
                        "Periodo", "Alcance", "Persona", "Códigos", "SIGED",
                        "SIGED.Ubicación", "SIGED.Fecha de asignación", "SIGED.Observación"
                    ]
                    cols_out_e2 = cols_vis_e2 + cols_est_e2 + ["Total general"]
                    filas_render_e2 = []
                    tipos_e2 = []
                    for prog_nom, sub_p in piv_e2.groupby("Programa", sort=False):
                        for _, r_e2 in sub_p.iterrows():
                            filas_render_e2.append({c: r_e2[c] for c in cols_out_e2})
                            tipos_e2.append("ITEM")
                        sub_row = {c: "" for c in cols_out_e2}
                        sub_row["Programa"] = f"Total {prog_nom}"
                        for cn in cols_est_e2 + ["Total general"]:
                            sub_row[cn] = float(sub_p[cn].sum())
                        filas_render_e2.append(sub_row)
                        tipos_e2.append("SUBTOTAL")

                    tot_row_e2 = {c: "" for c in cols_out_e2}
                    tot_row_e2["Programa"] = "Total general"
                    for cn in cols_est_e2 + ["Total general"]:
                        tot_row_e2[cn] = float(piv_e2[cn].sum())
                    filas_render_e2.append(tot_row_e2)
                    tipos_e2.append("TOTAL")

                    df_e2_show = pd.DataFrame(filas_render_e2)
                    for c_txt_e2 in [c for c in cols_vis_e2 if c not in ("Periodo", "Códigos", "SIGED")]:
                        df_e2_show[c_txt_e2] = df_e2_show[c_txt_e2].apply(_limp_celda_e2)
                    df_e2_show = df_e2_show.rename(columns={c: re.sub(r"\.+", " ", c).strip() for c in df_e2_show.columns})

                    fmt_num_e2 = {cn: (lambda x: "" if x == "" else f"{float(x):,.2f}") for cn in cols_est_e2 + ["Total general"]}

                    def _estilo_e2(row):
                        t_f = tipos_e2[row.name]
                        if t_f == "TOTAL":
                            return ["background-color: #DBEAFE; color: #1E3A8A; font-weight: 800; border-top: 2px solid #93C5FD;"] * len(row)
                        if t_f == "SUBTOTAL":
                            return ["background-color: #F1F5F9; color: #0F172A; font-weight: 800; border-top: 1px solid #CBD5E1;"] * len(row)
                        return [""] * len(row)

                    styler_e2 = (
                        df_e2_show.style
                        .format(fmt_num_e2)
                        .apply(_estilo_e2, axis=1)
                        .set_table_styles([
                            {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.78rem")]},
                            {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "7px 8px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap")]},
                            {"selector": "td", "props": [("padding", "5px 8px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)"), ("white-space", "nowrap")]},
                            {"selector": "td:nth-child(6), td:nth-child(9), td:nth-child(10)", "props": [("white-space", "nowrap !important"), ("line-height", "1.35")]},
                            {"selector": f"th:nth-child(n+{len(cols_vis_e2) + 1}), td:nth-child(n+{len(cols_vis_e2) + 1})", "props": [("text-align", "right !important")]}
                        ])

                    )
                    st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_e2.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)


                    st.markdown("##### ⚖️ Cuadre Mensual por Meta (APNOP Meta 61 y PP082 Meta 1) y Cruce Total por SIAF")

                    nombres_mes_mef_e2 = {
                        1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril", 5: "Mayo", 6: "Junio",
                        7: "Julio", 8: "Agosto", 9: "Setiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"
                    }

                    def _meta_desde_prog_e2(p_val):
                        ps = str(p_val or "").strip().upper()
                        if "APNOP" in ps or "61" in ps:
                            return "61"
                        if "PNSU" in ps or "082" in ps or ps == "1":
                            return "1"
                        return ""

                    def _etq_meta_e2(m_cod):
                        if m_cod == "61":
                            return "APNOP (Meta 61)"
                        if m_cod == "1":
                            return "PP082 (Meta 1)"
                        return f"Meta {m_cod}" if m_cod else "Sin Meta"

                    df_e2_ctrl = df_ejec2[df_ejec2["ESTADO.GENERAL"].notna()].copy()
                    df_e2_ctrl["_Meta"] = df_e2_ctrl.get("Programa", pd.Series("", index=df_e2_ctrl.index)).apply(_meta_desde_prog_e2)
                    df_e2_ctrl["_SIAF_Key"] = (
                        df_e2_ctrl.get("SIAF", pd.Series("", index=df_e2_ctrl.index))
                        .fillna("").astype(str).str.strip()
                        .str.replace(r"\.0$", "", regex=True).str.lstrip("0")
                    )

                    df_pbi_e2 = leer_hoja_segura("SIAF_PowerBI")
                    if not df_pbi_e2.empty and "expediente" in df_pbi_e2.columns:
                        df_p_e2 = df_pbi_e2.copy()
                        df_p_e2["_SIAF_Key"] = (
                            df_p_e2["expediente"].fillna("").astype(str).str.strip()
                            .str.replace(r"\.0$", "", regex=True).str.lstrip("0")
                        )
                        df_p_e2 = df_p_e2[df_p_e2["_SIAF_Key"] != ""].copy()
                        df_p_e2["Suma de Devengado"] = pd.to_numeric(df_p_e2.get("Suma de Devengado", 0.0), errors="coerce").fillna(0.0)
                        dt_p_e2 = parsear_fecha_excel_str(df_p_e2["fechaProceso"]) if "fechaProceso" in df_p_e2.columns else pd.Series(pd.NaT, index=df_p_e2.index)
                        df_p_e2["FECHA (mes)"] = dt_p_e2.dt.month.map(meses_abr_e2).fillna("(en blanco)")

                        def _meta_pbi_e2(row):
                            sec_s = str(row.get("sec", "")).strip().replace(".0", "")
                            if sec_s in ("61", "1"):
                                return sec_s
                            return _meta_desde_prog_e2(row.get("Unidad", ""))

                        df_p_e2["_Meta"] = df_p_e2.apply(_meta_pbi_e2, axis=1)
                        df_p_e2 = df_p_e2[df_p_e2["_Meta"].isin(["61", "1"])].copy()
                    else:
                        df_p_e2 = pd.DataFrame(columns=["_Meta", "_SIAF_Key", "FECHA (mes)", "Suma de Devengado"])

                    df_mef_e2 = df_mens[df_mens["Generica"].astype(str).str.startswith("2.3")].copy() if not df_mens.empty else pd.DataFrame()
                    if not df_mef_e2.empty:
                        inv_mef_e2 = {v: meses_abr_e2[k] for k, v in nombres_mes_mef_e2.items()}
                        df_mef_e2["FECHA (mes)"] = df_mef_e2["Mes"].map(inv_mef_e2).fillna("(en blanco)")
                        df_mef_e2["_Meta"] = df_mef_e2["Meta"].astype(str).str.strip()

                    meses_eval_e2 = meses_disp_e2 if sel_mes_e2 == "Todos" else [sel_mes_e2]
                    filas_res_meta = []
                    for m_abr in meses_eval_e2:
                        if m_abr == "(en blanco)":
                            continue
                        for m_cod in ["61", "1"]:
                            e2_dev_m = float(df_e2_ctrl[(df_e2_ctrl["FECHA (mes)"] == m_abr) & (df_e2_ctrl["_Meta"] == m_cod) & (df_e2_ctrl["ESTADO.GENERAL"] == "DEVENGADO")]["IMPORTE"].sum())
                            e2_pdev_m = float(df_e2_ctrl[(df_e2_ctrl["FECHA (mes)"] == m_abr) & (df_e2_ctrl["_Meta"] == m_cod) & (df_e2_ctrl["ESTADO.GENERAL"] == "POR DEVENGAR")]["IMPORTE"].sum())
                            pbi_dev_m = float(df_p_e2[(df_p_e2["FECHA (mes)"] == m_abr) & (df_p_e2["_Meta"] == m_cod)]["Suma de Devengado"].sum())
                            mef_dev_m = float(df_mef_e2[(df_mef_e2["FECHA (mes)"] == m_abr) & (df_mef_e2["_Meta"] == m_cod)]["Devengado"].sum()) if not df_mef_e2.empty else 0.0
                            filas_res_meta.append({
                                "Mes": m_abr,
                                "Programa / Meta": _etq_meta_e2(m_cod),
                                "Ejecucion2 DEVENGADO": e2_dev_m,
                                "Ejecucion2 POR DEVENGAR": e2_pdev_m,
                                "SIAF Sheet (PowerBI)": pbi_dev_m,
                                "Dif. vs SIAF Sheet": e2_dev_m - pbi_dev_m,
                                "MEF Mensual (2.3)": mef_dev_m,
                                "Dif. vs MEF": e2_dev_m - mef_dev_m
                            })

                    if filas_res_meta:
                        df_rm_e2 = pd.DataFrame(filas_res_meta)
                        tot_rm_e2 = {"Mes": "TOTAL", "Programa / Meta": ""}
                        for cn_r in df_rm_e2.columns[2:]:
                            tot_rm_e2[cn_r] = float(df_rm_e2[cn_r].sum())
                        df_rm_show = pd.concat([df_rm_e2, pd.DataFrame([tot_rm_e2])], ignore_index=True)

                        styler_rm_e2 = (
                            df_rm_show.style
                            .format({c: "{:,.2f}" for c in ["Ejecucion2 DEVENGADO", "Ejecucion2 POR DEVENGAR", "SIAF Sheet (PowerBI)", "MEF Mensual (2.3)"]} | {"Dif. vs SIAF Sheet": "{:+,.2f}", "Dif. vs MEF": "{:+,.2f}"})
                            .apply(lambda r: ["background-color: #DBEAFE; color: #1E3A8A; font-weight: 800; border-top: 2px solid #93C5FD;"] * len(r) if r["Mes"] == "TOTAL" else [""] * len(r), axis=1)
                            .map(lambda v: "color: #DC2626; font-weight: 800;" if abs(float(v)) >= 0.01 else "color: #059669; font-weight: 700;", subset=["Dif. vs SIAF Sheet", "Dif. vs MEF"])
                            .set_table_styles([
                                {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.80rem")]},
                                {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "7px 9px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap")]},
                                {"selector": "th:nth-child(n+3), td:nth-child(n+3)", "props": [("text-align", "right !important"), ("white-space", "nowrap")]},
                                {"selector": "td", "props": [("padding", "6px 9px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)")]}
                            ])
                        )
                        st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18); margin-bottom: 12px;'>{styler_rm_e2.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)
                    if not df_p_e2.empty:
                        e2_scope = df_e2_ctrl[df_e2_ctrl["_Meta"].isin(["61", "1"]) & (df_e2_ctrl["_SIAF_Key"] != "")].copy()
                        pbi_scope = df_p_e2.copy()
                        if sel_mes_e2 != "Todos":
                            e2_scope = e2_scope[e2_scope["FECHA (mes)"] == sel_mes_e2]
                            pbi_scope = pbi_scope[pbi_scope["FECHA (mes)"] == sel_mes_e2]

                        g_e2_s = e2_scope.groupby(["_Meta", "_SIAF_Key"], as_index=False).agg(
                            E2_Dev=("IMPORTE", lambda s: float(s[e2_scope.loc[s.index, "ESTADO.GENERAL"] == "DEVENGADO"].sum())),
                            E2_PorDev=("IMPORTE", lambda s: float(s[e2_scope.loc[s.index, "ESTADO.GENERAL"] == "POR DEVENGAR"].sum())),
                            Rubros_E2=("Genérica", lambda s: " + ".join(dict.fromkeys(str(x).strip() for x in s if str(x).strip()))),
                            Persona_E2=("Persona", lambda s: " / ".join(dict.fromkeys(str(x).strip() for x in s if str(x).strip())))
                        )
                        g_pbi_s = pbi_scope.groupby(["_Meta", "_SIAF_Key"], as_index=False).agg(
                            PBI_Dev=("Suma de Devengado", "sum"),
                            PBI_Neg=("Suma de Devengado", lambda s: float(s[s < 0].sum()))
                        )
                        anual_e2 = df_e2_ctrl[df_e2_ctrl["ESTADO.GENERAL"] == "DEVENGADO"].groupby(["_Meta", "_SIAF_Key"])["IMPORTE"].sum().to_dict()
                        anual_pbi = df_p_e2.groupby(["_Meta", "_SIAF_Key"])["Suma de Devengado"].sum().to_dict()

                        cruce_s = pd.merge(g_e2_s, g_pbi_s, on=["_Meta", "_SIAF_Key"], how="outer").fillna({
                            "E2_Dev": 0.0, "E2_PorDev": 0.0, "PBI_Dev": 0.0, "PBI_Neg": 0.0, "Rubros_E2": "", "Persona_E2": ""
                        })
                        cruce_s["Dif_Mes"] = (cruce_s["E2_Dev"] - cruce_s["PBI_Dev"]).round(2)
                        cruce_difs = cruce_s[cruce_s["Dif_Mes"].abs() >= 0.01].copy()

                        if cruce_difs.empty:
                            st.success(f"✅ Todos los SIAF de APNOP (Meta 61) y PP082 (Meta 1) cuadran al céntimo en **{sel_mes_e2}**.")
                        else:
                            def _explicar_dif_siaf(r):
                                k = (r["_Meta"], r["_SIAF_Key"])
                                dif_anual = round(float(anual_e2.get(k, 0.0)) - float(anual_pbi.get(k, 0.0)), 2)
                                if sel_mes_e2 != "Todos" and abs(dif_anual) < 0.01:
                                    return "📅 Desfase de mes (cuadra en el acumulado anual)"
                                if r["E2_Dev"] == 0.0 and r["E2_PorDev"] == 0.0 and abs(r["PBI_Dev"]) >= 0.01:
                                    return "🚨 Existe en SIAF Sheet pero no figura en Ejecucion2 en este mes"
                                if abs(r["PBI_Dev"]) < 0.01 and abs(r["E2_Dev"]) >= 0.01:
                                    return "⚠️ Figura DEVENGADO en Ejecucion2 pero no en SIAF Sheet en este mes"
                                if r["E2_PorDev"] > 0.01:
                                    return "🟡 Tiene saldo POR DEVENGAR en Ejecucion2 que ya devengó en SIAF"
                                if r["PBI_Neg"] < -0.01:
                                    return "🔴 Incluye devolución T6 negativa en SIAF Sheet"
                                return "🔍 Revisar suma agrupada del SIAF (ej. pasajes + viáticos)"

                            cruce_difs["Programa / Meta"] = cruce_difs["_Meta"].apply(_etq_meta_e2)
                            cruce_difs["SIAF"] = cruce_difs["_SIAF_Key"]
                            cruce_difs["Explicación"] = cruce_difs.apply(_explicar_dif_siaf, axis=1)
                            df_cs_show = cruce_difs[[
                                "Programa / Meta", "SIAF", "Persona_E2", "Rubros_E2",
                                "E2_Dev", "E2_PorDev", "PBI_Dev", "Dif_Mes", "Explicación"
                            ]].rename(columns={
                                "Persona_E2": "Persona (Ejecucion2)",
                                "Rubros_E2": "Rubros Agrupados",
                                "E2_Dev": "Total SIAF Ejecucion2",
                                "E2_PorDev": "Por Devengar E2",
                                "PBI_Dev": "Total SIAF Sheet",
                                "Dif_Mes": "Diferencia (E2 - Sheet)"
                            }).sort_values(["Programa / Meta", "SIAF"])

                            styler_cs = (
                                df_cs_show.style
                                .format({
                                    "Total SIAF Ejecucion2": "{:,.2f}",
                                    "Por Devengar E2": "{:,.2f}",
                                    "Total SIAF Sheet": "{:,.2f}",
                                    "Diferencia (E2 - Sheet)": "{:+,.2f}"
                                })
                                .map(lambda v: "color: #DC2626; font-weight: 800;", subset=["Diferencia (E2 - Sheet)"])
                                .set_table_styles([
                                    {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.79rem")]},
                                    {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "7px 8px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap")]},
                                    {"selector": "th:nth-child(5), th:nth-child(6), th:nth-child(7), th:nth-child(8), td:nth-child(5), td:nth-child(6), td:nth-child(7), td:nth-child(8)", "props": [("text-align", "right !important"), ("white-space", "nowrap")]},
                                    {"selector": "td", "props": [("padding", "5px 8px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)")]}
                                ])
                            )
                            st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_cs.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)
        if t_devengado is not None:
            if df_gasto is None or df_gasto.empty:
                st.info("Carga o sincroniza la hoja GASTO para visualizar Devengado.")
            else:
                meses_abr_dv = {
                    1: "Ene", 2: "Feb", 3: "Mar", 4: "Abr", 5: "May", 6: "Jun",
                    7: "Jul", 8: "Ago", 9: "Set", 10: "Oct", 11: "Nov", 12: "Dic"
                }

                def _prep_rama_dv(df_in, mapa_ren):
                    d = df_in.copy()
                    for col_orig, col_dest in mapa_ren.items():
                        d[col_dest] = d[col_orig] if col_orig in d.columns else None
                    return d

                df_dev_dv = _prep_rama_dv(df_gasto, {
                    "GASTO": "ESTADO",
                    "Mes.Devengue": "MES",
                    "Fecha.Devengue": "FECHA",
                    "Importe.Devengue": "IMPORTE",
                    "Exp.Solicitud": "SIGED.DE.INICIO",
                    "Exp.Devengado": "SIGED.DE.DEVENGADO"
                })
                df_ren_dv = _prep_rama_dv(df_gasto, {
                    "RENDICIÓN": "ESTADO",
                    "Mes.Proceso": "MES",
                    "Fecha.Proceso": "FECHA",
                    "Importe.Rendición": "IMPORTE",
                    "Exp.Devengado": "SIGED.DE.INICIO",
                    "Exp.Rendición": "SIGED.DE.DEVENGADO"
                })
                df_dv_all = pd.concat([df_ren_dv, df_dev_dv], ignore_index=True)
                df_dv_all["ESTADO_NORM"] = df_dv_all["ESTADO"].fillna("").astype(str).str.strip().str.upper()
                df_dv_all = df_dv_all[df_dv_all["ESTADO_NORM"].isin(["DEVENGADO", "RENDICIONES PAGADAS"])].copy()
                df_dv_all["IMPORTE"] = pd.to_numeric(df_dv_all["IMPORTE"], errors="coerce").fillna(0.0)
                df_dv_all = df_dv_all[df_dv_all["IMPORTE"].abs() >= 0.01].copy()

                df_dv_all["_DT_FECHA"] = parsear_fecha_excel_str(df_dv_all["FECHA"])
                df_dv_all["FECHA (mes)"] = df_dv_all["_DT_FECHA"].dt.month.map(meses_abr_dv).fillna("(en blanco)")

                def _siged_clave_dv(row):
                    dev_s = str(row.get("SIGED.DE.DEVENGADO") or "").strip()
                    ini_s = str(row.get("SIGED.DE.INICIO") or "").strip()
                    if dev_s.startswith(f"{anio_activo}-"):
                        return dev_s
                    if ini_s.startswith(f"{anio_activo}-"):
                        return ini_s
                    return "No.Aplica"

                df_dv_all["SIGED.CLAVE"] = df_dv_all.apply(_siged_clave_dv, axis=1)
                cols_sig_dv = [
                    "Número de registro", "Asunto", "Fecha de creación",
                    "Ubicación Persona", "Ubicación Área", "Observación", "Fecha de asignación"
                ]
                if df_siged is not None and not df_siged.empty and "Número de registro" in df_siged.columns:
                    ref_dv = df_siged.drop_duplicates("Número de registro").copy()
                    for cs in cols_sig_dv:
                        if cs not in ref_dv.columns:
                            ref_dv[cs] = ""
                    ref_dv = ref_dv[cols_sig_dv].rename(columns={cs: f"SIGED.{cs}" for cs in cols_sig_dv})
                    df_dv_all = df_dv_all.merge(ref_dv, left_on="SIGED.CLAVE", right_on="SIGED.Número de registro", how="left")
                else:
                    for cs in cols_sig_dv:
                        df_dv_all[f"SIGED.{cs}"] = ""

                orden_m_dv = [meses_abr_dv[i] for i in range(1, 13)]
                meses_disp_dv = [m for m in orden_m_dv if m in df_dv_all["FECHA (mes)"].unique()]
                if "(en blanco)" in df_dv_all["FECHA (mes)"].unique():
                    meses_disp_dv.append("(en blanco)")

                gens_dv_disp = sorted([
                    str(g).strip() for g in df_dv_all.get("Genérica", pd.Series("", index=df_dv_all.index)).dropna().unique()
                    if str(g).strip() and str(g).strip().lower() not in ("nan", "none", "0")
                ])
                fd1, fd2, fd3 = st.columns([0.9, 1.15, 1.25])
                with fd1:
                    sel_mes_dv = st.selectbox("FECHA (mes)", ["Todos"] + meses_disp_dv, key="dv_mes_sel")
                with fd2:
                    sel_est_dv = st.selectbox("Concepto", ["Ambos (Neto)", "DEVENGADO", "RENDICIONES PAGADAS"], key="dv_est_sel")
                with fd3:
                    sel_gen_dv = st.selectbox("Genérica", ["Todas (con practicantes)", "Sin practicantes"] + gens_dv_disp, index=1, key="dv_gen_sel")

                df_dv_f = df_dv_all.copy()
                if sel_mes_dv != "Todos":
                    df_dv_f = df_dv_f[df_dv_f["FECHA (mes)"] == sel_mes_dv]
                if sel_est_dv != "Ambos (Neto)":
                    df_dv_f = df_dv_f[df_dv_f["ESTADO_NORM"] == sel_est_dv]
                if sel_gen_dv == "Sin practicantes":
                    df_dv_f = df_dv_f[~df_dv_f.get("Genérica", pd.Series("", index=df_dv_f.index)).fillna("").astype(str).str.lower().str.contains("practic", na=False)]
                elif sel_gen_dv != "Todas (con practicantes)":
                    df_dv_f = df_dv_f[df_dv_f.get("Genérica", pd.Series("", index=df_dv_f.index)).fillna("").astype(str).str.strip() == sel_gen_dv]


                m_dev_sum = float(df_dv_f[df_dv_f["ESTADO_NORM"] == "DEVENGADO"]["IMPORTE"].sum())
                m_rpag_dv_sum = float(df_dv_f[df_dv_f["ESTADO_NORM"] == "RENDICIONES PAGADAS"]["IMPORTE"].sum())
                kd1, kd2, kd3 = st.columns(3)
                kd1.metric("🟢 Devengado", f"S/ {m_dev_sum:,.2f}")
                kd2.metric("🔵 Rendiciones Pagadas", f"S/ {m_rpag_dv_sum:,.2f}")
                kd3.metric("⚖️ Neto Devengado", f"S/ {m_dev_sum + m_rpag_dv_sum:,.2f}")
                if df_dv_f.empty:
                    st.info("Sin partidas en DEVENGADO ni RENDICIONES PAGADAS para este filtro.")
                else:
                    def _fmt_f_dv(s_col, con_hora=False):
                        dt_s = parsear_fecha_excel_str(s_col)
                        fmt_str = "%d/%m/%Y %H:%M:%S" if con_hora else "%d/%m/%Y"
                        return dt_s.dt.strftime(fmt_str).fillna(
                            s_col.fillna("").astype(str).str.strip().replace({"": "(en blanco)", "nan": "(en blanco)", "None": "(en blanco)"})
                        )

                    df_dv_f["FECHA"] = _fmt_f_dv(df_dv_f["FECHA"])
                    df_dv_f["Fecha.Inicio"] = _fmt_f_dv(df_dv_f.get("Fecha.Inicio", pd.Series("", index=df_dv_f.index)))
                    df_dv_f["Fecha.Fin"] = _fmt_f_dv(df_dv_f.get("Fecha.Fin", pd.Series("", index=df_dv_f.index)))
                    for c_f_dmy_dv in ["FECHA", "Fecha.Inicio", "Fecha.Fin"]:
                        dt_tmp_dv = parsear_fecha_excel_str(df_dv_f[c_f_dmy_dv])
                        df_dv_f[c_f_dmy_dv] = dt_tmp_dv.dt.strftime("%d/%m/%Y").fillna(df_dv_f[c_f_dmy_dv])
                    df_dv_f["SIGED.Fecha de asignación"] = _fmt_f_dv(df_dv_f["SIGED.Fecha de asignación"], con_hora=True)

                    df_dv_f["SIGED.Ubicación"] = [
                        _fmt_ubic_sigla(a, p)
                        for a, p in zip(df_dv_f["SIGED.Ubicación Área"], df_dv_f["SIGED.Ubicación Persona"])
                    ]


                    cols_fila_dv = [
                        "Programa", "FECHA", "Genérica", "ESTADO", "Actividad",
                        "Fecha.Inicio", "Fecha.Fin", "Alcance", "Persona", "SIGA",
                        "SIAF", "CCP", "OS", "SIGED.CLAVE", "SIGED.DE.INICIO",
                        "SIGED.Ubicación",
                        "SIGED.Fecha de asignación", "SIGED.Observación"
                    ]
                    for cf in cols_fila_dv:
                        if cf not in df_dv_f.columns:
                            df_dv_f[cf] = "(en blanco)"
                        else:
                            df_dv_f[cf] = df_dv_f[cf].fillna("").astype(str).str.strip().str.replace(r"\.0$", "", regex=True).replace({"": "(en blanco)", "nan": "(en blanco)", "None": "(en blanco)"})

                    piv_dv = df_dv_f.pivot_table(
                        index=cols_fila_dv,
                        columns="ESTADO_NORM",
                        values="IMPORTE",
                        aggfunc="sum",
                        fill_value=0.0
                    ).reset_index()

                    cols_val_dv = [c for c in ["DEVENGADO", "RENDICIONES PAGADAS"] if c in piv_dv.columns]
                    piv_dv["Total general"] = piv_dv[cols_val_dv].sum(axis=1)
                    piv_dv["_Ord_Fecha"] = pd.to_datetime(piv_dv["FECHA"], format="%d/%m/%Y", errors="coerce")
                    piv_dv = piv_dv.sort_values(
                        by=["Programa", "_Ord_Fecha", "Genérica", "ESTADO", "Persona"],
                        ascending=[True, False, True, True, True],
                        na_position="last"
                    ).drop(columns=["_Ord_Fecha"]).reset_index(drop=True)

                    def _limp_celda_dv(val):
                        return re.sub(
                            r"(?<=[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9])\.(?=[A-Za-zÁÉÍÓÚÜÑáéíóúüñ])",
                            " ",
                            str(val or "").replace("No.Aplica", "No Aplica")
                        )

                    piv_dv["Periodo"] = piv_dv.apply(
                        lambda r: f"<i>{_limp_celda_dv(r['Fecha.Inicio'])}</i> al <i>{_limp_celda_dv(r['Fecha.Fin'])}</i>",
                        axis=1
                    )
                    piv_dv["Códigos"] = piv_dv.apply(
                        lambda r: (
                            f"<b>SIGA:</b> <i>{_limp_celda_dv(r['SIGA'])}</i> · <b>CCP:</b> <i>{_limp_celda_dv(r['CCP'])}</i><br>"
                            f"<b>SIAF:</b> <i>{_limp_celda_dv(r['SIAF'])}</i> · <b>OS:</b> <i>{_limp_celda_dv(r['OS'])}</i>"
                        ),
                        axis=1
                    )
                    piv_dv["SIGED"] = piv_dv.apply(
                        lambda r: (
                            f"{_limp_celda_dv(r['SIGED.CLAVE'])}<br>"
                            f"<span style='font-style:italic; font-size:0.72rem; opacity:0.68;'>"
                            f"(Inicio: {_limp_celda_dv(r['SIGED.DE.INICIO'])})</span>"
                        ),
                        axis=1
                    )

                    cols_vis_dv = [
                        "Programa", "FECHA", "Genérica", "ESTADO", "Actividad",
                        "Periodo", "Alcance", "Persona", "Códigos", "SIGED",
                        "SIGED.Ubicación", "SIGED.Fecha de asignación", "SIGED.Observación"
                    ]
                    cols_out_dv = cols_vis_dv + cols_val_dv + ["Total general"]
                    filas_dv_out, tipos_dv = [], []
                    for prog_nom, sub_p in piv_dv.groupby("Programa", sort=False):
                        for _, r_dv in sub_p.iterrows():
                            filas_dv_out.append({c: r_dv[c] for c in cols_out_dv})
                            tipos_dv.append("ITEM")
                        sub_r = {c: "" for c in cols_out_dv}
                        sub_r["Programa"] = f"Total {prog_nom}"
                        for cn in cols_val_dv + ["Total general"]:
                            sub_r[cn] = float(sub_p[cn].sum())
                        filas_dv_out.append(sub_r)
                        tipos_dv.append("SUBTOTAL")

                    tot_dv = {c: "" for c in cols_out_dv}
                    tot_dv["Programa"] = "Total general"
                    for cn in cols_val_dv + ["Total general"]:
                        tot_dv[cn] = float(piv_dv[cn].sum())
                    filas_dv_out.append(tot_dv)
                    tipos_dv.append("TOTAL")

                    df_dv_show = pd.DataFrame(filas_dv_out)
                    for c_txt_dv in [c for c in cols_vis_dv if c not in ("Periodo", "Códigos", "SIGED")]:
                        df_dv_show[c_txt_dv] = df_dv_show[c_txt_dv].apply(_limp_celda_dv)
                    df_dv_show = df_dv_show.rename(columns={c: re.sub(r"\.+", " ", c).strip() for c in df_dv_show.columns})
                    fmt_dv = {cn: (lambda x: "" if x == "" else f"{float(x):,.2f}") for cn in cols_val_dv + ["Total general"]}

                    def _estilo_dv(row):
                        tf = tipos_dv[row.name]
                        if tf == "TOTAL":
                            return ["background-color: #DBEAFE; color: #1E3A8A; font-weight: 800; border-top: 2px solid #93C5FD;"] * len(row)
                        if tf == "SUBTOTAL":
                            return ["background-color: #F1F5F9; color: #0F172A; font-weight: 800; border-top: 1px solid #CBD5E1;"] * len(row)
                        return [""] * len(row)

                    styler_dv = (
                        df_dv_show.style
                        .format(fmt_dv)
                        .apply(_estilo_dv, axis=1)
                        .set_table_styles([
                            {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.78rem")]},
                            {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "7px 8px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap")]},
                            {"selector": "td", "props": [("padding", "5px 8px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)"), ("white-space", "nowrap")]},
                            {"selector": "td:nth-child(6), td:nth-child(9), td:nth-child(10)", "props": [("white-space", "nowrap !important"), ("line-height", "1.35")]},
                            {"selector": f"th:nth-child(n+{len(cols_vis_dv) + 1}), td:nth-child(n+{len(cols_vis_dv) + 1})", "props": [("text-align", "right !important")]}
                        ])
                    )

                    st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_dv.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)

        
        if t_por_dev is not None:
            if df_gasto is None or df_gasto.empty:
                st.info("Carga o sincroniza la hoja GASTO para visualizar Por Devengar.")
            else:
                meses_abr_pd = {
                    1: "Ene", 2: "Feb", 3: "Mar", 4: "Abr", 5: "May", 6: "Jun",
                    7: "Jul", 8: "Ago", 9: "Set", 10: "Oct", 11: "Nov", 12: "Dic"
                }

                def _prep_rama_pd(df_in, mapa_ren):
                    d = df_in.copy()
                    for col_orig, col_dest in mapa_ren.items():
                        d[col_dest] = d[col_orig] if col_orig in d.columns else None
                    return d

                df_dev_pd = _prep_rama_pd(df_gasto, {
                    "GASTO": "ESTADO",
                    "Mes.Devengue": "MES",
                    "Fecha.Devengue": "FECHA",
                    "Importe.Devengue": "IMPORTE",
                    "Exp.Solicitud": "SIGED.DE.INICIO",
                    "Exp.Devengado": "SIGED.DE.DEVENGADO"
                })
                df_ren_pd = _prep_rama_pd(df_gasto, {
                    "RENDICIÓN": "ESTADO",
                    "Mes.Proceso": "MES",
                    "Fecha.Proceso": "FECHA",
                    "Importe.Rendición": "IMPORTE",
                    "Exp.Devengado": "SIGED.DE.INICIO",
                    "Exp.Rendición": "SIGED.DE.DEVENGADO"
                })
                df_pd_all = pd.concat([df_ren_pd, df_dev_pd], ignore_index=True)
                df_pd_all["ESTADO_NORM"] = df_pd_all["ESTADO"].fillna("").astype(str).str.strip().str.upper()
                df_pd_all = df_pd_all[df_pd_all["ESTADO_NORM"].isin(["POR DEVENGAR", "RENDICIONES POR PAGAR"])].copy()
                df_pd_all["IMPORTE"] = pd.to_numeric(df_pd_all["IMPORTE"], errors="coerce").fillna(0.0)
                df_pd_all = df_pd_all[df_pd_all["IMPORTE"].abs() >= 0.01].copy()

                df_pd_all["_DT_FECHA"] = parsear_fecha_excel_str(df_pd_all["FECHA"])
                df_pd_all["FECHA (mes)"] = df_pd_all["_DT_FECHA"].dt.month.map(meses_abr_pd).fillna("(en blanco)")
                df_pd_all["Monto.Dev."] = pd.to_numeric(df_pd_all.get("Monto.Dev.", 0.0), errors="coerce").fillna(0.0)

                def _siged_clave_pd(row):
                    dev_s = str(row.get("SIGED.DE.DEVENGADO") or "").strip()
                    ini_s = str(row.get("SIGED.DE.INICIO") or "").strip()
                    if dev_s.startswith(f"{anio_activo}-"):
                        return dev_s
                    if ini_s.startswith(f"{anio_activo}-"):
                        return ini_s
                    return "No.Aplica"

                df_pd_all["SIGED.CLAVE"] = df_pd_all.apply(_siged_clave_pd, axis=1)
                cols_sig_pd = [
                    "Número de registro", "Asunto", "Fecha de creación",
                    "Ubicación Persona", "Ubicación Área", "Observación", "Fecha de asignación"
                ]
                if df_siged is not None and not df_siged.empty and "Número de registro" in df_siged.columns:
                    ref_pd = df_siged.drop_duplicates("Número de registro").copy()
                    for cs in cols_sig_pd:
                        if cs not in ref_pd.columns:
                            ref_pd[cs] = ""
                    ref_pd = ref_pd[cols_sig_pd].rename(columns={cs: f"SIGED.{cs}" for cs in cols_sig_pd})
                    df_pd_all = df_pd_all.merge(ref_pd, left_on="SIGED.CLAVE", right_on="SIGED.Número de registro", how="left")
                else:
                    for cs in cols_sig_pd:
                        df_pd_all[f"SIGED.{cs}"] = ""

                orden_m_pd = [meses_abr_pd[i] for i in range(1, 13)]
                meses_disp_pd = [m for m in orden_m_pd if m in df_pd_all["FECHA (mes)"].unique()]
                if "(en blanco)" in df_pd_all["FECHA (mes)"].unique():
                    meses_disp_pd.append("(en blanco)")

                gens_pd_disp = sorted([
                    str(g).strip() for g in df_pd_all.get("Genérica", pd.Series("", index=df_pd_all.index)).dropna().unique()
                    if str(g).strip() and str(g).strip().lower() not in ("nan", "none", "0")
                ])
                fp1, fp2, fp3 = st.columns([0.9, 1.15, 1.25])
                with fp1:
                    sel_mes_pd = st.selectbox("FECHA (mes)", ["Todos"] + meses_disp_pd, key="pd_mes_sel")
                with fp2:
                    sel_est_pd = st.selectbox("Concepto", ["Ambos (Neto)", "POR DEVENGAR", "RENDICIONES POR PAGAR"], key="pd_est_sel")
                with fp3:
                    sel_gen_pd = st.selectbox("Genérica", ["Todas (con practicantes)", "Sin practicantes"] + gens_pd_disp, index=1, key="pd_gen_sel")

                df_pd_f = df_pd_all.copy()
                if sel_mes_pd != "Todos":
                    df_pd_f = df_pd_f[df_pd_f["FECHA (mes)"] == sel_mes_pd]
                if sel_est_pd != "Ambos (Neto)":
                    df_pd_f = df_pd_f[df_pd_f["ESTADO_NORM"] == sel_est_pd]
                if sel_gen_pd == "Sin practicantes":
                    df_pd_f = df_pd_f[~df_pd_f.get("Genérica", pd.Series("", index=df_pd_f.index)).fillna("").astype(str).str.lower().str.contains("practic", na=False)]
                elif sel_gen_pd != "Todas (con practicantes)":
                    df_pd_f = df_pd_f[df_pd_f.get("Genérica", pd.Series("", index=df_pd_f.index)).fillna("").astype(str).str.strip() == sel_gen_pd]


                m_pdev_sum = float(df_pd_f[df_pd_f["ESTADO_NORM"] == "POR DEVENGAR"]["IMPORTE"].sum())
                m_rpag_sum = float(df_pd_f[df_pd_f["ESTADO_NORM"] == "RENDICIONES POR PAGAR"]["IMPORTE"].sum())
                kp1, kp2, kp3 = st.columns(3)
                kp1.metric("🟡 Por Devengar", f"S/ {m_pdev_sum:,.2f}")
                kp2.metric("🔴 Rendiciones por Pagar", f"S/ {m_rpag_sum:,.2f}")
                kp3.metric("⚖️ Neto Pendiente", f"S/ {m_pdev_sum + m_rpag_sum:,.2f}")

                if df_pd_f.empty:
                    st.success("Sin partidas pendientes en POR DEVENGAR ni RENDICIONES POR PAGAR para este filtro.")
                else:
                    def _fmt_f_pd(s_col, con_hora=False):
                        dt_s = parsear_fecha_excel_str(s_col)
                        fmt_str = "%d/%m/%Y %H:%M:%S" if con_hora else "%d/%m/%Y"
                        return dt_s.dt.strftime(fmt_str).fillna(
                            s_col.fillna("").astype(str).str.strip().replace({"": "(en blanco)", "nan": "(en blanco)", "None": "(en blanco)"})
                        )

                    dt_sc_pd = parsear_fecha_excel_str(df_pd_f["SIGED.Fecha de creación"])
                    df_pd_f["FECHA"] = _fmt_f_pd(df_pd_f["FECHA"])
                    df_pd_f["Fecha.Inicio"] = _fmt_f_pd(df_pd_f.get("Fecha.Inicio", pd.Series("", index=df_pd_f.index)))
                    df_pd_f["Fecha.Fin"] = _fmt_f_pd(df_pd_f.get("Fecha.Fin", pd.Series("", index=df_pd_f.index)))
                    df_pd_f["SIGED.Fecha de creación (mes)"] = dt_sc_pd.dt.month.map(meses_abr_pd).fillna("(en blanco)")
                    df_pd_f["SIGED.Fecha de creación"] = _fmt_f_pd(df_pd_f["SIGED.Fecha de creación"])
                    df_pd_f["SIGED.Fecha de asignación"] = _fmt_f_pd(df_pd_f["SIGED.Fecha de asignación"], con_hora=True)

                    def _situacion_fila_pd(row):
                        est_n = str(row.get("ESTADO_NORM", "")).strip().upper()
                        siaf_p = str(row.get("SIAF", "")).strip().replace(".0", "").lstrip("0")
                        pers_p = str(row.get("Persona", "")).strip().lower()
                        sol_p = str(row.get("SIGED.DE.INICIO", "")).strip().upper()
                        dev_p = str(row.get("SIGED.DE.DEVENGADO", "")).strip().upper()
                        ren_p = str(row.get("Exp.Rendición", "")).strip().upper()
                        m_dev_p = float(row.get("Monto.Dev.", 0.0) or 0.0)
                        ubic_area = str(row.get("SIGED.Ubicación Área", "")).strip().upper()
                        ubic_pers = str(row.get("SIGED.Ubicación Persona", "")).strip()
                        en_ut = ("UT" in ubic_area) or ("TESORER" in ubic_area)
                        ubic_det = f"{ubic_area} ({ubic_pers})".strip(" ()") if (ubic_area or ubic_pers) else "UT"
                        dt_fin_p = parsear_fecha_excel_str(pd.Series([row.get("Fecha.Fin", "")])).iloc[0]
                        dt_ini_p = parsear_fecha_excel_str(pd.Series([row.get("Fecha.Inicio", "")])).iloc[0]
                        hoy_p = pd.Timestamp.now(tz="America/Lima").date()

                        if est_n == "RENDICIONES POR PAGAR":
                            if not ren_p.startswith("202"):
                                hall_03 = []
                                for cod_ref in [dev_p, sol_p]:
                                    if cod_ref.startswith("202") and cod_ref in mapa_info_siged_all:
                                        obs_t = mapa_info_siged_all[cod_ref].get("Obs", "")
                                        for cit in extraer_expedientes_en_texto(obs_t):
                                            if cit not in [sol_p, dev_p, ren_p] and cit not in exps_gasto_set:
                                                hall_03.append(f"Obs: {cit}")
                                if not df_pend_gasto.empty:
                                    pg03 = df_pend_gasto[df_pend_gasto["TIPO_GESTION"].astype(str).str.startswith("03.")]
                                    apells = [w for w in pers_p.split() if len(w) > 3]
                                    for _, rpg in pg03.iterrows():
                                        exp_pg = str(rpg.get("Número de registro", "")).strip().upper()
                                        as_pg = str(rpg.get("Asunto", "")).lower()
                                        c_siaf = bool(siaf_p and len(siaf_p) >= 2 and re.search(rf"siaf[^\d]{{0,8}}0*{re.escape(siaf_p)}\b", as_pg))
                                        c_pers = (len(apells) >= 2 and sum(1 for a in apells if a in as_pg) >= 2)
                                        if c_siaf or c_pers:
                                            hall_03.append(f"SIGED: {exp_pg}")
                                if hall_03:
                                    return f"⚠️ Falta registrar Exp.Rendición en GASTO ({' | '.join(dict.fromkeys(hall_03))})"
                                d_hab = calcular_dias_habiles_desde(dt_fin_p)
                                if pd.notna(dt_fin_p):
                                    f_fin_d = dt_fin_p.date()
                                    f_ini_d = dt_ini_p.date() if pd.notna(dt_ini_p) else f_fin_d
                                    if hoy_p < f_ini_d:
                                        return f"🔵 Viaje programado (inicia {f_ini_d.strftime('%d/%m/%Y')})"
                                    if f_ini_d <= hoy_p <= f_fin_d:
                                        return f"🔵 En comisión (retorno {f_fin_d.strftime('%d/%m/%Y')})"
                                    if d_hab is not None and d_hab > 5:
                                        return f"🚨 Plazo vencido: {d_hab} d. hábiles sin rendir (máx. 5)"
                                    if d_hab in (4, 5):
                                        return f"⚠️ Por vencer rendición (Día {d_hab} de 5 hábiles)"
                                    return f"🔵 En plazo rendición (Día {d_hab} de 5 hábiles)"
                                return "🔵 Pendiente de rendición (sin Fecha Fin)"
                            if en_ut:
                                return f"⚠️ Alerta UT: T6 con Exp. {ren_p} ya en {ubic_det} (por pagar)"
                            return f"🔵 Seguimiento: T6 con Exp. {ren_p} en trámite"

                        if m_dev_p > 0.005:
                            return f"🚨 Descuadre: tiene Monto.Dev. S/ {m_dev_p:,.2f} pero sigue POR DEVENGAR"
                        if dev_p.startswith("202"):
                            if en_ut:
                                return f"⚠️ Alerta UT: Exp. {dev_p} ya en {ubic_det}, actualizar DEVENGADO en GASTO"
                            return f"🔵 Seguimiento: Tiene expediente por devengar ({dev_p})"
                        if sol_p.startswith("202"):
                            obs_sol = mapa_info_siged_all.get(sol_p, {}).get("Obs", "")
                            cits_sol = [c for c in extraer_expedientes_en_texto(obs_sol) if c != sol_p] if obs_sol else []
                            if cits_sol:
                                return f"⚠️ Falta registrar Exp. Devengado detectado en Obs ({cits_sol[0]})"
                            if en_ut:
                                return f"⚠️ Alerta UT: Solicitud {sol_p} ya en {ubic_det}, revisar devengue"
                            return f"🔵 Seguimiento: En curso con solicitud {sol_p} (sin Exp. Devengado)"
                        return "🔵 Programado por devengar (sin expediente)"

                    df_pd_f["Situación / Ajuste"] = df_pd_f.apply(_situacion_fila_pd, axis=1)

                    for c_f_dmy_pd in ["FECHA", "Fecha.Inicio", "Fecha.Fin"]:
                        dt_tmp_pd = parsear_fecha_excel_str(df_pd_f[c_f_dmy_pd])
                        df_pd_f[c_f_dmy_pd] = dt_tmp_pd.dt.strftime("%d/%m/%Y").fillna(df_pd_f[c_f_dmy_pd])

                    df_pd_f["SIGED.Ubicación"] = [
                        _fmt_ubic_sigla(a, p)
                        for a, p in zip(df_pd_f["SIGED.Ubicación Área"], df_pd_f["SIGED.Ubicación Persona"])
                    ]


                    cols_fila_pd = [
                        "Programa", "FECHA", "Genérica", "ESTADO", "Situación / Ajuste", "Actividad",
                        "Fecha.Inicio", "Fecha.Fin", "Alcance", "Persona", "SIGA",
                        "SIAF", "CCP", "OS", "SIGED.CLAVE", "SIGED.DE.INICIO",
                        "SIGED.Ubicación",
                        "SIGED.Fecha de asignación", "SIGED.Observación"
                    ]

                    for cf in cols_fila_pd:
                        if cf not in df_pd_f.columns:
                            df_pd_f[cf] = "(en blanco)"
                        else:
                            df_pd_f[cf] = df_pd_f[cf].fillna("").astype(str).str.strip().str.replace(r"\.0$", "", regex=True).replace({"": "(en blanco)", "nan": "(en blanco)", "None": "(en blanco)"})

                    piv_pd = df_pd_f.pivot_table(
                        index=cols_fila_pd,
                        columns="ESTADO_NORM",
                        values="IMPORTE",
                        aggfunc="sum",
                        fill_value=0.0
                    ).reset_index()

                    cols_val_pd = [c for c in ["POR DEVENGAR", "RENDICIONES POR PAGAR"] if c in piv_pd.columns]
                    piv_pd["Total general"] = piv_pd[cols_val_pd].sum(axis=1)

                    def _prio_sev_pd(sit_txt):
                        s = str(sit_txt or "")
                        if s.startswith("⛔"):
                            return 0
                        if s.startswith("🚨"):
                            return 1
                        if s.startswith("⚠️"):
                            return 2
                        if s.startswith("🔵"):
                            return 3
                        return 4

                    piv_pd["_Prio_Sev"] = piv_pd["Situación / Ajuste"].apply(_prio_sev_pd)
                    piv_pd = piv_pd.sort_values(
                        by=["Programa", "_Prio_Sev", "FECHA", "Genérica", "ESTADO", "Persona"],
                        ascending=[True, True, True, True, True, True]
                    ).drop(columns=["_Prio_Sev"]).reset_index(drop=True)

                    def _limp_celda_pd(val):
                        return re.sub(
                            r"(?<=[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9])\.(?=[A-Za-zÁÉÍÓÚÜÑáéíóúüñ])",
                            " ",
                            str(val or "").replace("No.Aplica", "No Aplica")
                        )

                    piv_pd["Periodo"] = piv_pd.apply(
                        lambda r: f"<i>{_limp_celda_pd(r['Fecha.Inicio'])}</i> al <i>{_limp_celda_pd(r['Fecha.Fin'])}</i>",
                        axis=1
                    )
                    piv_pd["Códigos"] = piv_pd.apply(
                        lambda r: (
                            f"<b>SIGA:</b> <i>{_limp_celda_pd(r['SIGA'])}</i> · <b>CCP:</b> <i>{_limp_celda_pd(r['CCP'])}</i><br>"
                            f"<b>SIAF:</b> <i>{_limp_celda_pd(r['SIAF'])}</i> · <b>OS:</b> <i>{_limp_celda_pd(r['OS'])}</i>"
                        ),
                        axis=1
                    )
                    piv_pd["SIGED"] = piv_pd.apply(
                        lambda r: (
                            f"{_limp_celda_pd(r['SIGED.CLAVE'])}<br>"
                            f"<span style='font-style:italic; font-size:0.72rem; "
                            f"{'color:#0C4A6E;' if str(r.get('Situación / Ajuste', '')).startswith('🔵') else 'opacity:0.68;'}'>"
                            f"(Inicio: {_limp_celda_pd(r['SIGED.DE.INICIO'])})</span>"
                        ),
                        axis=1
                    )


                    cols_vis_pd = [
                        "Programa", "FECHA", "Genérica", "ESTADO", "Situación / Ajuste", "Actividad",
                        "Periodo", "Alcance", "Persona", "Códigos", "SIGED",
                        "SIGED.Ubicación", "SIGED.Fecha de asignación", "SIGED.Observación"
                    ]
                    cols_out_pd = cols_vis_pd + cols_val_pd + ["Total general"]
                    filas_pd_out, tipos_pd = [], []
                    for prog_nom, sub_p in piv_pd.groupby("Programa", sort=False):
                        for _, r_pd in sub_p.iterrows():
                            filas_pd_out.append({c: r_pd[c] for c in cols_out_pd})
                            tipos_pd.append("ITEM")
                        sub_r = {c: "" for c in cols_out_pd}
                        sub_r["Programa"] = f"Total {prog_nom}"
                        for cn in cols_val_pd + ["Total general"]:
                            sub_r[cn] = float(sub_p[cn].sum())
                        filas_pd_out.append(sub_r)
                        tipos_pd.append("SUBTOTAL")

                    tot_pd = {c: "" for c in cols_out_pd}
                    tot_pd["Programa"] = "Total general"
                    for cn in cols_val_pd + ["Total general"]:
                        tot_pd[cn] = float(piv_pd[cn].sum())
                    filas_pd_out.append(tot_pd)
                    tipos_pd.append("TOTAL")

                    df_pd_show = pd.DataFrame(filas_pd_out)
                    for c_txt_pd in [c for c in cols_vis_pd if c not in ("Periodo", "Códigos", "SIGED")]:
                        df_pd_show[c_txt_pd] = df_pd_show[c_txt_pd].apply(_limp_celda_pd)
                    df_pd_show = df_pd_show.rename(columns={c: re.sub(r"\.+", " ", c).strip() for c in df_pd_show.columns})
                    fmt_pd = {cn: (lambda x: "" if x == "" else f"{float(x):,.2f}") for cn in cols_val_pd + ["Total general"]}

                    def _estilo_pd(row):
                        tf = tipos_pd[row.name]
                        if tf == "TOTAL":
                            return ["background-color: #DBEAFE; color: #1E3A8A; font-weight: 800; border-top: 2px solid #93C5FD;"] * len(row)
                        if tf == "SUBTOTAL":
                            return ["background-color: #E2E8F0; color: #0F172A; font-weight: 800; border-top: 1px solid #94A3B8; border-bottom: 1px solid #CBD5E1;"] * len(row)
                        sit_f = str(row.get("Situación / Ajuste", ""))
                        if sit_f.startswith("🚨"):
                            return ["background-color: #FEE2E2; color: #991B1B;"] * len(row)
                        if sit_f.startswith("⚠️"):
                            return ["background-color: #FEF3C7;"] * len(row)
                        if sit_f.startswith("🔵"):
                            return ["background-color: #E0F2FE; color: #0369A1;"] * len(row)
                        return [""] * len(row)

                    styler_pd = (
                        df_pd_show.style
                        .format(fmt_pd)
                        .apply(_estilo_pd, axis=1)
                        .set_table_styles([
                            {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.78rem")]},
                            {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "7px 8px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap")]},
                            {"selector": "td", "props": [("padding", "5px 8px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)"), ("white-space", "nowrap")]},
                            {"selector": "td:nth-child(7), td:nth-child(10), td:nth-child(11)", "props": [("white-space", "nowrap !important"), ("line-height", "1.35")]},
                            {"selector": f"th:nth-child(n+{len(cols_vis_pd) + 1}), td:nth-child(n+{len(cols_vis_pd) + 1})", "props": [("text-align", "right !important")]}
                        ])
                    )

                    st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_pd.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)


        if t_rend_pend is not None:
            st.markdown("##### ⏰ Rendiciones Pendientes y Control de Plazos (Máx. 5 días hábiles post-retorno)")
            if df_gasto is None or df_gasto.empty:
                st.info("Carga o sincroniza la hoja GASTO para visualizar Rendiciones Pendientes.")
            else:
                df_rp = df_gasto.copy()
                col_g_rp = "Genérica" if "Genérica" in df_rp.columns else ("Generica" if "Generica" in df_rp.columns else None)
                if col_g_rp:
                    s_grp = df_rp[col_g_rp].fillna("").astype(str).str.lower()
                    df_rp = df_rp[s_grp.str.contains("viat|viát", na=False) & (~s_grp.str.contains("practic", na=False))].copy()

                for cn_rp in ["Monto.Dev.", "Importe.Devengue", "Monto.Por.Rendir", "Importe.Rendición"]:
                    if cn_rp not in df_rp.columns:
                        df_rp[cn_rp] = 0.0
                    df_rp[cn_rp] = pd.to_numeric(df_rp[cn_rp], errors="coerce").fillna(0.0)

                dt_ini_rp = parsear_fecha_excel_str(df_rp["Fecha.Inicio"]) if "Fecha.Inicio" in df_rp.columns else pd.Series(pd.NaT, index=df_rp.index)
                dt_fin_rp = parsear_fecha_excel_str(df_rp["Fecha.Fin"]) if "Fecha.Fin" in df_rp.columns else pd.Series(pd.NaT, index=df_rp.index)
                dt_dev_rp = parsear_fecha_excel_str(df_rp["Fecha.Devengue"]) if "Fecha.Devengue" in df_rp.columns else pd.Series(pd.NaT, index=df_rp.index)
                dt_pro_rp = parsear_fecha_excel_str(df_rp["Fecha.Proceso"]) if "Fecha.Proceso" in df_rp.columns else pd.Series(pd.NaT, index=df_rp.index)

                df_pg_rp03 = df_pend_gasto[df_pend_gasto["TIPO_GESTION"].astype(str).str.startswith("03.")].copy() if not df_pend_gasto.empty else pd.DataFrame()
                hoy_rp = pd.Timestamp.now(tz="America/Lima").date()
                filas_rp = []
                excl_siged_rp = 0

                for idx_rp, rr in df_rp.iterrows():
                    est_ren_rp = str(rr.get("RENDICIÓN", "")).strip().upper()
                    exp_ren_rp = str(rr.get("Exp.Rendición", "")).strip().upper()
                    raw_devol_rp = str(rr.get("Monto.Devuelto", "")).strip().lower()
                    dt_mef_rp = parsear_fecha_excel_str(pd.Series([rr.get("Fech.PagoMEF", "")])).iloc[0]
                    ya_pagada = ("pagad" in est_ren_rp) or ("pagado" in raw_devol_rp) or pd.notna(dt_mef_rp)
                    if ya_pagada or exp_ren_rp.startswith("202"):
                        continue

                    siaf_rp = str(rr.get("SIAF", "")).strip().replace(".0", "")
                    siaf_l_rp = siaf_rp.lstrip("0")
                    sol_rp = str(rr.get("Exp.Solicitud", "")).strip().upper()
                    dev_rp = str(rr.get("Exp.Devengado", "")).strip().upper()
                    pers_rp = str(rr.get("Persona", "")).strip().lower()

                    ya_en_siged = False
                    for cod_ref in [dev_rp, sol_rp]:
                        if cod_ref.startswith("202") and cod_ref in mapa_info_siged_all:
                            obs_txt = mapa_info_siged_all[cod_ref].get("Obs", "")
                            if any(c not in [sol_rp, dev_rp, exp_ren_rp] and c not in exps_gasto_set for c in extraer_expedientes_en_texto(obs_txt)):
                                ya_en_siged = True
                                break

                    if not ya_en_siged and not df_pg_rp03.empty:
                        apellidos_rp = [p for p in pers_rp.split() if len(p) > 3]
                        for _, rpg in df_pg_rp03.iterrows():
                            asunto_pg = str(rpg.get("Asunto", "")).lower()
                            c_siaf = bool(siaf_l_rp and len(siaf_l_rp) >= 2 and re.search(rf"siaf[^\d]{{0,8}}0*{re.escape(siaf_l_rp)}\b", asunto_pg))
                            c_pers = (len(apellidos_rp) >= 2 and sum(1 for a in apellidos_rp if a in asunto_pg) >= 2)
                            if c_siaf or c_pers:
                                ya_en_siged = True
                                break

                    if ya_en_siged:
                        excl_siged_rp += 1
                        continue
                    imp_proy_r = float(rr["Importe.Rendición"]) if abs(float(rr["Importe.Rendición"])) > 0.001 else float(rr["Monto.Por.Rendir"])
                    dfin_r = dt_fin_rp.loc[idx_rp]
                    dini_r = dt_ini_rp.loc[idx_rp]
                    ddev_r = dt_dev_rp.loc[idx_rp]
                    dpro_r = dt_pro_rp.loc[idx_rp]
                    d_hab_r = calcular_dias_habiles_desde(dfin_r)

                    if pd.isna(dfin_r):
                        sit_plazo = "🔍 Sin Fecha Fin registrada"
                        prio_rp = 3
                    elif hoy_rp < (dini_r.date() if pd.notna(dini_r) else dfin_r.date()):
                        sit_plazo = "📅 Viaje programado"
                        prio_rp = 5
                    elif (dini_r.date() if pd.notna(dini_r) else dfin_r.date()) <= hoy_rp <= dfin_r.date():
                        sit_plazo = "✈️ En comisión / Retorna hoy"
                        prio_rp = 4
                    elif d_hab_r is not None and d_hab_r > 5:
                        sit_plazo = f"🚨 VENCIDO ({d_hab_r} d. hábiles | +{d_hab_r - 5} de atraso)"
                        prio_rp = 0
                    elif d_hab_r in (4, 5):
                        sit_plazo = f"⚠️ Por vencer (Día {d_hab_r} de 5 hábiles)"
                        prio_rp = 1
                    else:
                        sit_plazo = f"🔍 En plazo (Día {d_hab_r} de 5 hábiles)"
                        prio_rp = 2

                    dest_txt = " — ".join(
                        x for x in [
                            str(rr.get("Alcance", "")).strip(),
                            str(rr.get("Destino", "")).strip(),
                            str(rr.get("Actividad", "")).strip()
                        ]
                        if x and x.lower() not in ["nan", "none"]
                    )
                    filas_rp.append({
                        "_Prio": prio_rp,
                        "_Dias": d_hab_r if d_hab_r is not None else -1,
                        "Situación Plazo": sit_plazo,
                        "Dirección": resolver_direccion_fila(rr, ["Exp.Devengado", "Exp.Solicitud"]),
                        "Persona": str(rr.get("Persona", "")).strip(),
                        "Comisión / Destino": dest_txt,
                        "Fecha Inicio": dini_r.strftime("%d/%m/%Y") if pd.notna(dini_r) else "",
                        "Fecha Fin": dfin_r.strftime("%d/%m/%Y") if pd.notna(dfin_r) else "",
                        "Fecha Devengue": ddev_r.strftime("%d/%m/%Y") if pd.notna(ddev_r) else "",
                        "SIAF": siaf_rp,
                        "Exp. Devengado": str(rr.get("Exp.Devengado", "")).strip(),
                        "Fecha Proy. Rend.": dpro_r.strftime("%d/%m/%Y") if pd.notna(dpro_r) else "",
                        "Viático Dev. S/": float(rr["Monto.Dev."]) if float(rr["Monto.Dev."]) > 0 else float(rr["Importe.Devengue"]),
                        "Proy. Rendición S/": imp_proy_r
                    })

                if excl_siged_rp > 0:
                    st.caption(f"ℹ️ Se excluyeron **{excl_siged_rp}** comisión(es) que ya tienen expediente de rendición en SIGED/UT y solo faltan digitar en `GASTO` (visibles en **🧾 Rendiciones**).")

                if not filas_rp:
                    st.success("No hay rendiciones pendientes abiertas sin expediente de rendición.")
                else:
                    df_rp_all = pd.DataFrame(filas_rp).sort_values(by=["_Prio", "_Dias", "SIAF"], ascending=[True, False, False])
                    fr1, fr2 = st.columns([1.0, 1.3])
                    with fr1:
                        sel_dir_rp = st.selectbox("Dirección", ["Todas"] + sorted([x for x in df_rp_all["Dirección"].unique() if x]), key="rp_dir_sel")
                    with fr2:
                        sel_sit_rp = st.selectbox("Filtrar por plazo", ["Todas", "🚨 Solo vencidas (>5 d. hábiles)", "⚠️ Por vencer (Día 4-5)", "🔍 En plazo / En comisión / Programadas"], key="rp_sit_sel")

                    df_rp_v = df_rp_all.copy()
                    if sel_dir_rp != "Todas":
                        df_rp_v = df_rp_v[df_rp_v["Dirección"] == sel_dir_rp]
                    if sel_sit_rp == "🚨 Solo vencidas (>5 d. hábiles)":
                        df_rp_v = df_rp_v[df_rp_v["Situación Plazo"].str.startswith("🚨")]
                    elif sel_sit_rp == "⚠️ Por vencer (Día 4-5)":
                        df_rp_v = df_rp_v[df_rp_v["Situación Plazo"].str.startswith("⚠️")]
                    elif sel_sit_rp == "🔍 En plazo / En comisión / Programadas":
                        df_rp_v = df_rp_v[df_rp_v["Situación Plazo"].str.startswith(("🔍", "✈️", "📅"))]

                    n_venc_rp = int(df_rp_v["Situación Plazo"].str.startswith("🚨").sum())
                    kr1, kr2, kr3 = st.columns(3)
                    kr1.metric("📋 Total Pendientes", f"{len(df_rp_v):,}")
                    kr2.metric("🚨 Plazo Vencido (>5 d. háb.)", f"{n_venc_rp:,}")
                    kr3.metric("💸 Proyección Rendición", f"S/ {df_rp_v['Proy. Rendición S/'].sum():,.2f}")

                    df_rp_show = df_rp_v.drop(columns=["_Prio", "_Dias"]).reset_index(drop=True)
                    styler_rp = (
                        df_rp_show.style
                        .format({"Viático Dev. S/": "{:,.2f}", "Proy. Rendición S/": "{:,.2f}"})
                        .apply(lambda r: ["background-color: #FEE2E2; color: #991B1B;"] * len(r) if str(r["Situación Plazo"]).startswith("🚨") else (["background-color: #FEF3C7;"] * len(r) if str(r["Situación Plazo"]).startswith("⚠️") else [""] * len(r)), axis=1)
                        .set_table_styles([
                            {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.79rem")]},
                            {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "7px 8px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap")]},
                            {"selector": "th:nth-last-child(-n+2), td:nth-last-child(-n+2)", "props": [("text-align", "right !important"), ("font-weight", "700")]},
                            {"selector": "td", "props": [("padding", "6px 8px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)"), ("white-space", "nowrap")]},
                            {"selector": "td:nth-child(1), td:nth-child(3), td:nth-child(4)", "props": [("white-space", "normal !important"), ("min-width", "160px"), ("max-width", "260px")]}
                        ])
                    )
                    st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_rp.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)

        # =========================================================================
        # PESTAÑA: ✈️ Vuelos (USD/PEN) - 3 Estados (PROGRAMADO / SOLICITADO / DEVENGADO)
        # =========================================================================
        if t_vuelos is not None:
            if df_gasto is None or df_gasto.empty:
                st.info("Sube o sincroniza el archivo GASTO para visualizar Vuelos.")
            else:
                df_h8 = df_gasto.copy()
                col_gen_8 = "Genérica" if "Genérica" in df_h8.columns else ("Generica" if "Generica" in df_h8.columns else None)
                df_h8["_Raw_Monto_Dev"] = df_h8["Monto.Dev."].fillna("").astype(str).str.strip() if "Monto.Dev." in df_h8.columns else ""
                for c_n in ["Monto.USD", "Importe.Devengue", "Monto.Dev.", "Monto.Por.Devengar"]:
                    if c_n not in df_h8.columns:
                        df_h8[c_n] = 0.0
                    df_h8[c_n] = pd.to_numeric(df_h8[c_n], errors="coerce").fillna(0.0)
    
                mask_imp_v8 = df_h8["Importe.Devengue"].abs() <= 0.001
                df_h8.loc[mask_imp_v8, "Importe.Devengue"] = df_h8.loc[mask_imp_v8, "Monto.Dev."] + df_h8.loc[mask_imp_v8, "Monto.Por.Devengar"]
    
                if col_gen_8:
                    s_gen8 = df_h8[col_gen_8].astype(str).str.lower()
                    mask_vuelos = (s_gen8.str.contains("vuelo", na=False) | (df_h8["Monto.USD"].abs() > 0)) & (~s_gen8.str.contains("viat|viát|practic", na=False))
                    df_h8 = df_h8[mask_vuelos].copy()
                else:
                    df_h8 = df_h8[df_h8["Monto.USD"].abs() > 0].copy()
    
    
                for c_txt in ["Programa", "Fuente", "GASTO", "Mes.Devengue", "Actividad", "Persona", "SIGA", "SIAF", "CCP", "OS", "Exp.Solicitud", "Exp.Devengado"]:
                    if c_txt not in df_h8.columns:
                        df_h8[c_txt] = ""
                    df_h8[c_txt] = df_h8[c_txt].fillna("").astype(str).str.strip()
                    if c_txt in ["SIAF", "CCP", "SIGA"]:
                        df_h8[c_txt] = df_h8[c_txt].str.replace(r"\.0$", "", regex=True)
    
                dt_ini8 = parsear_fecha_excel_str(df_h8["Fecha.Inicio"]) if "Fecha.Inicio" in df_h8.columns else pd.Series(pd.NaT, index=df_h8.index)
                dt_fin8 = parsear_fecha_excel_str(df_h8["Fecha.Fin"]) if "Fecha.Fin" in df_h8.columns else pd.Series(pd.NaT, index=df_h8.index)
                dt_dev8 = parsear_fecha_excel_str(df_h8["Fecha.Devengue"]) if "Fecha.Devengue" in df_h8.columns else pd.Series(pd.NaT, index=df_h8.index)
                df_h8["_DT_Inicio"] = dt_ini8
                df_h8["Fecha.Inicio"] = dt_ini8.dt.strftime("%d/%m/%Y").fillna("")
                df_h8["Fecha.Fin"] = dt_fin8.dt.strftime("%d/%m/%Y").fillna("")
                df_h8["Fecha.Devengue"] = dt_dev8.dt.strftime("%d/%m/%Y").fillna("")
                df_h8["Mes.Devengue"] = formatear_mes_anio_gasto(df_h8["Mes.Devengue"], dt_dev8)
                df_h8["Dirección"] = df_h8.apply(lambda r: resolver_direccion_fila(r, ["Exp.Solicitud", "Exp.Devengado"]), axis=1)
    
                # Mapa auxiliar de Fecha.Devengue por expediente de referencia en GASTO
                mapa_fdev_por_exp_v = {}
                mapa_alc_por_exp_v = {}
                mapa_fini_por_exp_v = {}
                for _, rx_v in df_gasto.iterrows():
                    f_raw_v = rx_v.get("Fecha.Devengue", "")
                    dt_rx_v = parsear_fecha_excel_str(pd.Series([f_raw_v])).iloc[0]
                    f_fmt_v = dt_rx_v.strftime("%d/%m/%Y") if pd.notna(dt_rx_v) else ""

                    fi_raw_v = rx_v.get("Fecha.Inicio", "")
                    dt_fi_v = parsear_fecha_excel_str(pd.Series([fi_raw_v])).iloc[0]
                    fi_fmt_v = dt_fi_v.strftime("%d/%m/%Y") if pd.notna(dt_fi_v) else ""

                    alc_v = " ".join(str(rx_v.get("Alcance", "") or "").replace(".", " ").split())
                    if alc_v.lower() in ("nan", "none", "no aplica", "-"):
                        alc_v = ""

                    exp_dev_row = str(rx_v.get("Exp.Devengado", "")).strip().upper()
                    if exp_dev_row.startswith("202"):
                        if f_fmt_v and exp_dev_row not in mapa_fdev_por_exp_v:
                            mapa_fdev_por_exp_v[exp_dev_row] = f_fmt_v
                        if alc_v and exp_dev_row not in mapa_alc_por_exp_v:
                            mapa_alc_por_exp_v[exp_dev_row] = alc_v
                        if fi_fmt_v and exp_dev_row not in mapa_fini_por_exp_v:
                            mapa_fini_por_exp_v[exp_dev_row] = fi_fmt_v

                    for c_ex_v in ("Exp.Dev.De.Ref.1", "Exp.Dev.De.Ref.2", "Exp.Solicitud"):
                        cod_ex_v = str(rx_v.get(c_ex_v, "")).strip().upper()
                        if cod_ex_v.startswith("202"):
                            if f_fmt_v and cod_ex_v not in mapa_fdev_por_exp_v:
                                mapa_fdev_por_exp_v[cod_ex_v] = f_fmt_v
                            if alc_v and cod_ex_v not in mapa_alc_por_exp_v:
                                mapa_alc_por_exp_v[cod_ex_v] = alc_v
                            if fi_fmt_v and cod_ex_v not in mapa_fini_por_exp_v:
                                mapa_fini_por_exp_v[cod_ex_v] = fi_fmt_v


                estados_v, dev_detectados, alertas_v, ubic_h8 = [], [], [], []
                fechas_dev_v, es_saldo_favor_v = [], []
                for _, r in df_h8.iterrows():
                    est_orig = str(r.get("GASTO", "")).strip().upper()
                    sol = str(r.get("Exp.Solicitud", "")).strip().upper()
                    dev = str(r.get("Exp.Devengado", "")).strip().upper()
                    ref1 = str(r.get("Exp.Dev.De.Ref.1", "")).strip().upper()
                    ref2 = str(r.get("Exp.Dev.De.Ref.2", "")).strip().upper()
                    reb1 = str(r.get("Exp.Rebaja", "")).strip().upper()
                    reb2 = str(r.get("Exp.Rebaja2", "")).strip().upper()
                    reb3 = str(r.get("Exp.Rebaja3", "")).strip().upper()
                    m_dev8 = float(r.get("Monto.Dev.", 0.0))
                    m_pdev8 = float(r.get("Monto.Por.Devengar", 0.0))
                    obs_sol = mapa_info_siged_all.get(sol, {}).get("Obs", "")
                    raw_mdev_txt = str(r.get("_Raw_Monto_Dev", "")).strip()
                    texto_fila_v = " ".join(
                        [raw_mdev_txt] + [
                            str(r.get(c_sf, "") or "")
                            for c_sf in (
                                "GASTO", "Detalle", "Concepto", "Descripción", "Descripcion",
                                "Observación", "Observacion", "Actividad", "OS", "SIAF"
                            )
                        ]
                    ).lower()
                    texto_fila_v = f"{texto_fila_v} {obs_sol.lower()}"
                    raw_mdev_low = raw_mdev_txt.lower()
                    pagado_sf = (
                        ("pagad" in raw_mdev_low and "saldo" in raw_mdev_low)
                        or ("saldo a favor" in texto_fila_v)
                        or ("saldo favor" in texto_fila_v)
                    )

                    exp_dev_hallado = ""
                    if not dev.startswith("202") and sol.startswith("202") and obs_sol:
                        cits = [c for c in extraer_expedientes_en_texto(obs_sol) if c != sol]
                        if cits:
                            exp_dev_hallado = cits[0]

                    if pagado_sf:
                        exp_ref_sf = next(
                            (x for x in (reb1, reb2, reb3, dev, ref1, ref2, exp_dev_hallado) if x and x.startswith("202")),
                            ""
                        )
                        f_ref_sf = mapa_fdev_por_exp_v.get(exp_ref_sf, "") or str(r.get("Fecha.Devengue", "")).strip()
                        alc_ref_sf = mapa_alc_por_exp_v.get(exp_ref_sf, "")
                        fini_ref_sf = mapa_fini_por_exp_v.get(exp_ref_sf, "")
                        if not fini_ref_sf and raw_mdev_txt:
                            m_fb = re.search(r"(\d{1,2})[./](\d{1,2})[./](\d{2,4})", raw_mdev_txt)
                            if m_fb:
                                fini_ref_sf = f"{int(m_fb.group(1)):02d}/{int(m_fb.group(2)):02d}/{m_fb.group(3)}"

                        tramo_dest = f" a {alc_ref_sf}" if alc_ref_sf else ""
                        tramo_fec = f" ({fini_ref_sf})" if fini_ref_sf else ""
                        det_sf = f"Saldo del pasaje{tramo_dest}{tramo_fec}"

                        estados_v.append("🔵 PAGADO CON SALDO")
                        dev_detectados.append(f"(Ref.: {exp_ref_sf})" if exp_ref_sf else "")
                        fechas_dev_v.append(f"(Ref.: {f_ref_sf})" if f_ref_sf else "")
                        alertas_v.append(det_sf)
                        es_saldo_favor_v.append(True)


                    elif est_orig == "DEVENGADO" or dev.startswith("202") or m_dev8 > 0.005:
                        estados_v.append("🟢 DEVENGADO")
                        dev_detectados.append(dev)
                        fechas_dev_v.append(str(r.get("Fecha.Devengue", "")).strip())
                        es_saldo_favor_v.append(False)
                        if m_pdev8 > 0.005 or m_dev8 <= 0.005:
                            alertas_v.append(f"🚨 Descuadre: tiene Exp/Estado Devengado pero queda Por Devengar S/ {m_pdev8:,.2f}")
                        elif est_orig != "DEVENGADO" or not dev.startswith("202"):
                            alertas_v.append("⚠️ Falta ajustar estado/expediente en GASTO")
                        else:
                            alertas_v.append("✅ OK en GASTO")
                    elif exp_dev_hallado:
                        estados_v.append("🟢 DEVENGADO")
                        dev_detectados.append(f"{exp_dev_hallado} (Obs)")
                        fechas_dev_v.append(str(r.get("Fecha.Devengue", "")).strip())
                        es_saldo_favor_v.append(False)
                        alertas_v.append(f"⚠️ Falta ajustar en GASTO (Devengado en Obs: {exp_dev_hallado})")
                    elif sol.startswith("202"):
                        estados_v.append("🟡 SOLICITADO")
                        dev_detectados.append("")
                        fechas_dev_v.append(str(r.get("Fecha.Devengue", "")).strip())
                        es_saldo_favor_v.append(False)
                        alertas_v.append("⏳ En curso (sin Exp. Devengado)")
                    else:
                        estados_v.append("⚪ PROGRAMADO")
                        dev_detectados.append("")
                        fechas_dev_v.append(str(r.get("Fecha.Devengue", "")).strip())
                        es_saldo_favor_v.append(False)
                        alertas_v.append("📅 Programado (sin expediente)")

                    cod_ubic = exp_dev_hallado if exp_dev_hallado else (dev if dev.startswith("202") else sol)
                    u_txt = mapa_info_siged_all.get(cod_ubic, {}).get("Ubic") or mapa_ua_full.get(cod_ubic, {}).get("Ubic") or r["Dirección"]
                    ubic_h8.append(u_txt)

                df_h8["Estado Vuelo"] = estados_v
                df_h8["Exp.Devengado"] = dev_detectados
                df_h8["Fecha.Devengue"] = fechas_dev_v
                df_h8["Situación / Ajuste"] = alertas_v
                df_h8["SIGED.Ubicación"] = ubic_h8
                df_h8["_Es_Saldo_Favor"] = es_saldo_favor_v
                df_h8["Monto.USD"] = df_h8["Monto.USD"].where(~df_h8["_Es_Saldo_Favor"], 0.0)
                df_h8["Importe S/"] = df_h8["Importe.Devengue"].where(~df_h8["_Es_Saldo_Favor"], 0.0)

                df_pg_vue = _filtrar_por_imputar_por_rubro("vuelos")
                if not df_pg_vue.empty:
                    filas_nv = []
                    for _, rp in df_pg_vue.iterrows():
                        cod_p = str(rp.get("Número de registro", "")).strip().upper()
                        asunto_p = str(rp.get("Asunto", "")).strip()
                        adm_p = str(rp.get("Administrado", "")).strip()
                        area_p = str(rp.get("Área", "DRE")).strip().upper()
                        ubic_p = f"{rp.get('Ubicación Área', '')} ({rp.get('Ubicación Persona', '')})".strip(" ()") or area_p
                        dt_p = rp.get("Fecha_Creacion_DT", pd.NaT)
                        fec_p = dt_p.strftime("%d/%m/%Y") if pd.notna(dt_p) else str(rp.get("Fecha de creación", "")).strip()
                        mes_p = dt_p.strftime("%m/%Y") if pd.notna(dt_p) else "Sin mes"
                        m_siaf_p = re.search(r"siaf[^\d]{0,8}0*(\d{2,6})", asunto_p, re.IGNORECASE)
                        filas_nv.append({
                            "Programa": "", "Fuente": "",
                            "Estado Vuelo": "⚠️ POR IMPUTAR",
                            "Situación / Ajuste": f"⚠️ Nuevo en SIGED (Por imputar en GASTO): registrar {cod_p}",
                            "Actividad": asunto_p, "Fecha.Inicio": "", "Fecha.Fin": "",
                            "_DT_Inicio": dt_p,
                            "Dirección": area_p if area_p in ("SDEM", "SRT", "DRE", "UA") else "DRE",
                            "Persona": adm_p if adm_p not in ("", "0", "nan", "None", "-") else "",
                            "SIGA": "", "CCP": "", "SIAF": m_siaf_p.group(1) if m_siaf_p else "", "OS": "",
                            "Exp.Solicitud": "", "Exp.Devengado": cod_p,
                            "Fecha.Devengue": fec_p, "Mes.Devengue": mes_p,
                            "SIGED.Ubicación": ubic_p, "Monto.USD": 0.0, "Importe S/": 0.0
                        })
                    df_h8 = pd.concat([pd.DataFrame(filas_nv), df_h8], ignore_index=True)
                    dt_ini8 = df_h8["_DT_Inicio"]
   
                df_h8["_Mes_Ini8"] = dt_ini8.dt.strftime("%m/%Y").fillna("Sin fecha")
    
                h8_1, h8_2, h8_3, h8_4, h8_5, h8_6 = st.columns([0.85, 0.9, 0.8, 1.05, 1.2, 1.05])
                with h8_1:
                    sel_mesini_8 = st.selectbox("Mes Inicio", ["Todos"] + sorted([x for x in df_h8["_Mes_Ini8"].unique() if x != "Sin fecha"], reverse=True), key="h8_mesini")
                with h8_2:
                    sel_mesdev_8 = st.selectbox("Mes Devengue", ["Todos"] + sorted([x for x in df_h8["Mes.Devengue"].unique() if x and x != "Sin mes"], reverse=True), key="h8_mesdev")
                with h8_3:
                    sel_dir_8 = st.selectbox("Dirección", ["Todas"] + sorted([x for x in df_h8["Dirección"].unique() if x]), key="h8_dir")
                with h8_4:
                    sel_est_8 = st.selectbox("Estado Vuelo", ["Todos", "⚪ PROGRAMADO", "🟡 SOLICITADO", "🟢 DEVENGADO", "🔵 PAGADO CON SALDO"], key="h8_est")
                with h8_5:
                    sel_sit_8 = st.selectbox("Situación / Ajuste", [
                        "Todos",
                        "🚨 Descuadres de devengue",
                        "⚠️ Pendientes de ajuste en GASTO",
                        "🔍 Hacer seguimiento (Por devengar)"
                    ], key="h8_sit")
                with h8_6:
                    sel_per_8 = st.selectbox("Persona", ["Todas"] + sorted([x for x in df_h8["Persona"].unique() if x]), key="h8_per")
    
                vb_txt, vb_limp = st.columns([5.2, 0.85])
                with vb_txt:
                    txt_busq_8 = st.text_input(
                        "Buscar en Vuelos",
                        placeholder="🔎 Buscar en Vuelos: SIAF, SIGA, OS, expediente, persona o actividad...",
                        key="h8_txt",
                        label_visibility="collapsed"
                    )
                with vb_limp:
                    if st.button("🧹 Limpiar", key="btn_limp_h8", use_container_width=True):
                        for k in ["h8_mesini", "h8_mesdev", "h8_dir", "h8_est", "h8_sit", "h8_per", "h8_txt"]:
                            st.session_state.pop(k, None)
                        st.rerun()
    
                if sel_mesini_8 != "Todos":
                    df_h8 = df_h8[df_h8["_Mes_Ini8"] == sel_mesini_8]
                if sel_mesdev_8 != "Todos":
                    df_h8 = df_h8[df_h8["Mes.Devengue"] == sel_mesdev_8]
                if sel_dir_8 != "Todas":
                    df_h8 = df_h8[df_h8["Dirección"] == sel_dir_8]
                if sel_est_8 != "Todos":
                    df_h8 = df_h8[df_h8["Estado Vuelo"] == sel_est_8]
                if sel_sit_8 == "🚨 Descuadres de devengue":
                    df_h8 = df_h8[df_h8["Situación / Ajuste"].str.startswith("🚨")]
                elif sel_sit_8 == "⚠️ Pendientes de ajuste en GASTO":
                    df_h8 = df_h8[df_h8["Situación / Ajuste"].str.startswith("⚠️")]
                elif sel_sit_8 == "🔍 Hacer seguimiento (Por devengar)":
                    df_h8 = df_h8[df_h8["Situación / Ajuste"].str.startswith("🔍")]
                if sel_per_8 != "Todas":
                    df_h8 = df_h8[df_h8["Persona"] == sel_per_8]
                if txt_busq_8 and txt_busq_8.strip():
                    t_8 = txt_busq_8.strip().lower()
                    blob_8 = df_h8.fillna("").astype(str).agg(" ".join, axis=1).str.lower()
                    df_h8 = df_h8[blob_8.str.contains(re.escape(t_8), na=False)]
    
    
                df_h8 = ordenar_tabla_operativa(df_h8, "Estado Vuelo", "_DT_Inicio")
    
    
    
                if df_h8.empty:
                    st.info("Sin registros de vuelos para los filtros seleccionados.")
                else:
                    def _limp_celda_h8(val):
                        return re.sub(
                            r"(?<=[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9])\.(?=[A-Za-zÁÉÍÓÚÜÑáéíóúüñ])",
                            " ",
                            str(val or "").replace("No.Aplica", "No Aplica")
                        ).strip()

                    def _fmt_periodo_h8(r):
                        fi = _limp_celda_h8(r.get("Fecha.Inicio", ""))
                        ff = _limp_celda_h8(r.get("Fecha.Fin", ""))
                        if fi and ff:
                            return f"<i>{fi}</i> al <i>{ff}</i>"
                        return f"<i>{fi or ff}</i>" if (fi or ff) else ""

                    def _fmt_codigos_h8(r):
                        siga_v = _limp_celda_h8(r.get("SIGA", "")) or "No Aplica"
                        ccp_v = _limp_celda_h8(r.get("CCP", "")) or "No Aplica"
                        siaf_v = _limp_celda_h8(r.get("SIAF", "")) or "No Aplica"
                        os_v = _limp_celda_h8(r.get("OS", "")) or "No Aplica"
                        return (
                            f"<b>SIGA:</b> <i>{siga_v}</i> · <b>CCP:</b> <i>{ccp_v}</i><br>"
                            f"<b>SIAF:</b> <i>{siaf_v}</i> · <b>OS:</b> <i>{os_v}</i>"
                        )

                    def _fmt_siged_h8(r):
                        dev_v = _limp_celda_h8(r.get("Exp.Devengado", ""))
                        sol_v = _limp_celda_h8(r.get("Exp.Solicitud", ""))
                        sit_v = str(r.get("Situación / Ajuste", ""))
                        estilo_sub = "color:#0C4A6E;" if sit_v.startswith("🔍") else "opacity:0.68;"
                        if dev_v and sol_v and dev_v != sol_v:
                            return (
                                f"{dev_v}<br>"
                                f"<span style='font-style:italic; font-size:0.72rem; {estilo_sub}'>"
                                f"(Inicio: {sol_v})</span>"
                            )
                        return dev_v or sol_v

                    df_h8_tab = df_h8.copy()
                    df_h8_tab["Periodo"] = df_h8_tab.apply(_fmt_periodo_h8, axis=1)
                    df_h8_tab["Códigos"] = df_h8_tab.apply(_fmt_codigos_h8, axis=1)
                    df_h8_tab["SIGED"] = df_h8_tab.apply(_fmt_siged_h8, axis=1)

                    cols_h8_show = [
                        "Programa", "Fuente", "Estado Vuelo", "Situación / Ajuste", "Actividad",
                        "Periodo", "Dirección", "Persona", "Códigos", "SIGED",
                        "Fecha.Devengue", "SIGED.Ubicación", "Monto.USD", "Importe S/"
                    ]
                    df_h8_tab = df_h8_tab[cols_h8_show].copy()
                    mask_sf_tab = df_h8["_Es_Saldo_Favor"].fillna(False).to_numpy()
                    tot_h8 = {c: "" for c in df_h8_tab.columns}
                    tot_h8["Programa"] = "TOTAL GENERAL"
                    tot_h8["Monto.USD"] = float(df_h8.loc[~mask_sf_tab, "Monto.USD"].sum())
                    tot_h8["Importe S/"] = float(df_h8.loc[~mask_sf_tab, "Importe S/"].sum())
                    df_h8_tab["Monto.USD"] = df_h8_tab["Monto.USD"].astype(object)
                    df_h8_tab["Importe S/"] = df_h8_tab["Importe S/"].astype(object)
                    df_h8_tab.loc[mask_sf_tab, "Monto.USD"] = "No aplica"
                    df_h8_tab.loc[mask_sf_tab, "Importe S/"] = "No aplica"
                    df_h8_tab = pd.concat([df_h8_tab, pd.DataFrame([tot_h8])], ignore_index=True)

                    def estilo_h8(row):
                        if str(row["Programa"]) == "TOTAL GENERAL":
                            return ["background-color: #DBEAFE; color: #1E3A8A; font-weight: 800; border-top: 2px solid #93C5FD;"] * len(row)
                        if str(row["Situación / Ajuste"]).startswith("🚨"):
                            return ["background-color: #FEE2E2; color: #991B1B;"] * len(row)
                        if str(row["Situación / Ajuste"]).startswith("⚠️"):
                            return ["background-color: #FEF3C7;"] * len(row)
                        if str(row["Situación / Ajuste"]).startswith("🔍"):
                            return ["background-color: #E0F2FE; color: #0369A1;"] * len(row)
                        return [""] * len(row)

                    df_h8_tab = limpiar_puntos_texto(df_h8_tab, ["Actividad"])
                    df_h8_tab = formatear_cabeceras_ejecutivas(df_h8_tab)
                    styler_h8 = (
                        df_h8_tab.style
                        .format({
                            "Monto USD": lambda v: v if isinstance(v, str) else f"{float(v):,.3f}",
                            "Importe S/": lambda v: v if isinstance(v, str) else f"{float(v):,.2f}"
                        })
                        .apply(estilo_h8, axis=1)
                        .set_table_styles([
                            {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.78rem")]},
                            {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "7px 8px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap"), ("text-align", "left !important")]},
                            {"selector": "th:nth-last-child(-n+2), td:nth-last-child(-n+2)", "props": [("text-align", "right !important"), ("font-weight", "700")]},
                            {"selector": "td", "props": [("padding", "5px 8px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)"), ("white-space", "nowrap")]},
                            {"selector": "td:nth-child(4), td:nth-child(5), td:nth-child(8), td:nth-child(12)", "props": [("white-space", "normal !important"), ("min-width", "145px"), ("max-width", "230px")]},
                            {"selector": "td:nth-child(6), td:nth-child(9), td:nth-child(10)", "props": [("white-space", "nowrap !important"), ("line-height", "1.35")]}
                        ])
                    )

                    st.caption(f"Mostrando **{len(df_h8):,}** registros detallados de Vuelos (ordenados por Fecha de Inicio descendente)")
                    st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_h8.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)
    
    
        # =========================================================================
        # PESTAÑA: 🧳 Viáticos - 3 Estados (PROGRAMADO / SOLICITADO / DEVENGADO)
        # =========================================================================
        if t_viaticos is not None:
            if df_gasto is None or df_gasto.empty:
                st.info("Sube o sincroniza el archivo GASTO para visualizar Viáticos.")
            else:
                df_v12 = df_gasto.copy()
                for c_n in ["Importe.Devengue", "Monto.Dev.", "Monto.Por.Devengar", "Monto.Devuelto", "Monto.Por.Rendir"]:
                    if c_n not in df_v12.columns:
                        df_v12[c_n] = 0.0
                    df_v12[c_n] = pd.to_numeric(df_v12[c_n], errors="coerce").fillna(0.0)
    
                mask_imp_v12 = df_v12["Importe.Devengue"].abs() <= 0.001
                df_v12.loc[mask_imp_v12, "Importe.Devengue"] = df_v12.loc[mask_imp_v12, "Monto.Dev."] + df_v12.loc[mask_imp_v12, "Monto.Por.Devengar"]
    
                for c_txt, def_v in [("Programa", "SIN PROGRAMA"), ("Fuente", "SIN FUENTE"), ("GASTO", "POR DEVENGAR"), ("RENDICIÓN", "SIN RENDICIÓN"), ("Mes.Devengue", ""), ("Actividad", ""), ("Persona", ""), ("SIGA", ""), ("SIAF", ""), ("CCP", ""), ("Exp.Solicitud", ""), ("Exp.Devengado", ""), ("Exp.Rendición", "")]:
                    if c_txt not in df_v12.columns:
                        df_v12[c_txt] = def_v
                    df_v12[c_txt] = df_v12[c_txt].fillna("").astype(str).str.strip()
                    if c_txt in ["SIGA", "SIAF", "CCP"]:
                        df_v12[c_txt] = df_v12[c_txt].str.replace(r"\.0$", "", regex=True)
    
                col_gen_12 = "Genérica" if "Genérica" in df_v12.columns else ("Generica" if "Generica" in df_v12.columns else None)
                if col_gen_12:
                    s_gen12 = df_v12[col_gen_12].astype(str).str.lower()
                    mask_v12 = s_gen12.str.contains("viat|viát", na=False) & (~s_gen12.str.contains("practic", na=False))
                else:
                    mask_v12 = (df_v12["Monto.Por.Rendir"].abs() > 0) | (df_v12["Monto.Devuelto"].abs() > 0)
                df_v12 = df_v12[mask_v12].copy()
    
                dt_ini_v = parsear_fecha_excel_str(df_v12["Fecha.Inicio"]) if "Fecha.Inicio" in df_v12.columns else pd.Series(pd.NaT, index=df_v12.index)
                dt_fin_v = parsear_fecha_excel_str(df_v12["Fecha.Fin"]) if "Fecha.Fin" in df_v12.columns else pd.Series(pd.NaT, index=df_v12.index)
                dt_dev_v = parsear_fecha_excel_str(df_v12["Fecha.Devengue"]) if "Fecha.Devengue" in df_v12.columns else pd.Series(pd.NaT, index=df_v12.index)
                df_v12["_DT_Inicio"] = dt_ini_v
                df_v12["Fecha.Inicio"] = dt_ini_v.dt.strftime("%d/%m/%Y").fillna("")
                df_v12["Fecha.Fin"] = dt_fin_v.dt.strftime("%d/%m/%Y").fillna("")
                df_v12["Fecha.Devengue"] = dt_dev_v.dt.strftime("%d/%m/%Y").fillna("")
                df_v12["_Mes_Ini_V"] = dt_ini_v.dt.strftime("%m/%Y").fillna("Sin fecha")
                df_v12["Mes.Devengue"] = formatear_mes_anio_gasto(df_v12["Mes.Devengue"], dt_dev_v)
                df_v12["Dirección"] = df_v12.apply(lambda r: resolver_direccion_fila(r, ["Exp.Devengado", "Exp.Solicitud"]), axis=1)
    
                df_pg_v02 = df_pend_gasto[df_pend_gasto["TIPO_GESTION"].astype(str).str.startswith("02.")].copy() if not df_pend_gasto.empty else pd.DataFrame()
    
                col_f_tram_v = next((c for c in df_v12.columns if any(k in c.lower() for k in ["fecha.tram", "fecha.trám", "fecha.sol", "fech.sol", "fech.tram"])), None)
                dt_tram_v = parsear_fecha_excel_str(df_v12[col_f_tram_v]) if col_f_tram_v else pd.Series(pd.NaT, index=df_v12.index)
                df_v12["_DT_Tram"] = dt_tram_v
    
                mapa_fcrea_siged = {}
                if not df_siged.empty and "Número de registro" in df_siged.columns and "Fecha_Creacion_DT" in df_siged.columns:
                    mapa_fcrea_siged = df_siged.drop_duplicates("Número de registro").set_index("Número de registro")["Fecha_Creacion_DT"].to_dict()
    
                hoy_lima_v = pd.Timestamp.now(tz="America/Lima").date()
                est_viat_list, alerta_viat_list, ubic_viat_list, obs_dir_viat_list = [], [], [], []
    
                for idx_v, r in df_v12.iterrows():
                    col_gasto_est = str(r.get("GASTO", "")).strip().upper()
                    dev_r = str(r.get("Exp.Devengado", "")).strip().upper()
                    sol_r = str(r.get("Exp.Solicitud", "")).strip().upper()
                    siaf_r = str(r.get("SIAF", "")).strip().lstrip("0")
                    pers_r = str(r.get("Persona", "")).strip().lower()
                    m_dev = float(r.get("Monto.Dev.", 0.0))
                    m_pdev = float(r.get("Monto.Por.Devengar", 0.0))
                    tiene_exp_dev = dev_r.startswith("202")
                    tiene_exp_sol = sol_r.startswith("202")
    
                    cod_ub = dev_r if tiene_exp_dev else sol_r
                    u_txt = mapa_info_siged_all.get(cod_ub, {}).get("Ubic") or mapa_ua_full.get(cod_ub, {}).get("Ubic") or r["Dirección"]
                    ubic_viat_list.append(u_txt)
    
                    # Directiva GAF-ARF-DI002 Num. 7.1.1.2 (10 días hábiles de anticipación)
                    dt_ini_row = dt_ini_v.loc[idx_v]
                    dt_sol_real = mapa_fcrea_siged.get(sol_r) or mapa_fcrea_siged.get(dev_r) or dt_tram_v.loc[idx_v]
                    alerta_num7112 = ""
                    if pd.notna(dt_ini_row):
                        f_ini_d = dt_ini_row.date()
                        if pd.notna(dt_sol_real):
                            f_sol_d = dt_sol_real.date()
                            dias_ant = int(np.busday_count(f_sol_d, f_ini_d)) if f_ini_d >= f_sol_d else -int(np.busday_count(f_ini_d, f_sol_d))
                            if dias_ant < 10:
                                alerta_num7112 = f"⚠️ Incumple Num. 7.1.1.2 Dir. GAF-ARF-DI002: Solicitado con {dias_ant} d. hábiles (el {f_sol_d.strftime('%d/%m/%Y')}, mín. 10)"
                        elif not tiene_exp_dev and not tiene_exp_sol:
                            dias_rest_sol = int(np.busday_count(hoy_lima_v, f_ini_d)) if f_ini_d >= hoy_lima_v else -int(np.busday_count(f_ini_d, hoy_lima_v))
                            if dias_rest_sol < 0:
                                alerta_num7112 = f"🚨 Incumple Num. 7.1.1.2 Dir. GAF-ARF-DI002: Viaje ya inició ({f_ini_d.strftime('%d/%m/%Y')}) sin solicitud registrada"
                            elif dias_rest_sol < 10:
                                alerta_num7112 = f"🚨 URGENTE Num. 7.1.1.2 Dir. GAF-ARF-DI002: Quedan {dias_rest_sol} d. hábiles para viaje ({f_ini_d.strftime('%d/%m/%Y')}) sin solicitud (mín. 10)"
                            elif dias_rest_sol <= 12:
                                alerta_num7112 = f"⏰ Preventivo Num. 7.1.1.2: Quedan {dias_rest_sol} d. hábiles para iniciar trámite (mín. 10)"
    
                    obs_dir_viat_list.append(alerta_num7112)
    
                    pend_02 = []
                    if not tiene_exp_dev and not df_pg_v02.empty:
                        apellidos = [p for p in pers_r.split() if len(p) > 3]
                        for _, rpg in df_pg_v02.iterrows():
                            exp_pg = str(rpg.get("Número de registro", "")).strip().upper()
                            asunto_pg = str(rpg.get("Asunto", "")).lower()
                            c_siaf = (siaf_r and len(siaf_r) >= 2 and re.search(rf"siaf[^\d]{{0,8}}0*{re.escape(siaf_r)}\b", asunto_pg))
                            c_pers = (len(apellidos) >= 2 and sum(1 for a in apellidos if a in asunto_pg) >= 2)
                            if c_siaf or c_pers:
                                pend_02.append(exp_pg)
    
                    if col_gasto_est == "DEVENGADO" or m_dev > 0.005:
                        est_viat_list.append("🟢 DEVENGADO")
                        if m_pdev > 0.005 or col_gasto_est != "DEVENGADO" or m_dev <= 0.005:
                            base_al = f"🚨 Descuadre: revisar GASTO vs Por Devengar (S/ {m_pdev:,.2f})"
                        elif not tiene_exp_dev:
                            txt_dev_act = dev_r if dev_r else "vacío"
                            base_al = f"⚠️ Falta Exp. Devengado en GASTO (actual: {txt_dev_act})"
                        else:
                            base_al = "✅ OK en GASTO"
                    elif tiene_exp_dev:
                        est_viat_list.append("🟡 SOLICITADO")
                        if re.search(r"\bUT\b|TESORER", u_txt.upper()):
                            base_al = f"⚠️ Alerta UT: Ya en UT, actualizar Monto.Dev. en GASTO (S/ {m_pdev:,.2f})"
                        else:
                            base_al = f"🔍 Hacer seguimiento: Tiene expediente por devengar (S/ {m_pdev:,.2f})"
                    else:
                        est_viat_list.append("⚪ PROGRAMADO")
                        if pend_02:
                            base_al = f"⚠️ Falta registrar Exp. Devengado ({pend_02[0]})"
                        else:
                            base_al = "📅 Programado (en curso / sin expediente)"
    
                    alerta_viat_list.append(base_al)
    
    
                df_v12["Estado Viático"] = est_viat_list
                df_v12["Situación / Ajuste"] = alerta_viat_list
                df_v12["_Obs_Dir_Viat"] = obs_dir_viat_list
                df_v12["SIGED.Ubicación"] = ubic_viat_list
    
                df_v12["Importe S/"] = df_v12["Importe.Devengue"]
                df_pg_via = _filtrar_por_imputar_por_rubro("viaticos")
                if not df_pg_via.empty:
                    filas_nvi = []
                    for _, rp in df_pg_via.iterrows():
                        cod_p = str(rp.get("Número de registro", "")).strip().upper()
                        asunto_p = str(rp.get("Asunto", "")).strip()
                        adm_p = str(rp.get("Administrado", "")).strip()
                        area_p = str(rp.get("Área", "DRE")).strip().upper()
                        ubic_p = f"{rp.get('Ubicación Área', '')} ({rp.get('Ubicación Persona', '')})".strip(" ()") or area_p
                        dt_p = rp.get("Fecha_Creacion_DT", pd.NaT)
                        fec_p = dt_p.strftime("%d/%m/%Y") if pd.notna(dt_p) else str(rp.get("Fecha de creación", "")).strip()
                        mes_p = dt_p.strftime("%m/%Y") if pd.notna(dt_p) else "Sin mes"
                        m_siaf_p = re.search(r"siaf[^\d]{0,8}0*(\d{2,6})", asunto_p, re.IGNORECASE)
                        filas_nvi.append({
                            "Programa": "", "Fuente": "",
                            "Estado Viático": "⚠️ POR IMPUTAR",
                            "Situación / Ajuste": f"⚠️ Nuevo en SIGED (Por imputar en GASTO): registrar {cod_p}",
                            "Actividad": asunto_p, "Fecha.Inicio": "", "Fecha.Fin": "",
                            "_DT_Inicio": dt_p, "_Mes_Ini_V": "Sin fecha",
                            "Dirección": area_p if area_p in ("SDEM", "SRT", "DRE", "UA") else "DRE",
                            "Persona": adm_p if adm_p not in ("", "0", "nan", "None", "-") else "",
                            "SIGA": "", "CCP": "", "SIAF": m_siaf_p.group(1) if m_siaf_p else "",
                            "Exp.Devengado": cod_p, "Fecha.Devengue": fec_p, "Mes.Devengue": mes_p,
                            "SIGED.Ubicación": ubic_p, "Importe S/": 0.0
                        })
                    df_v12 = pd.concat([pd.DataFrame(filas_nvi), df_v12], ignore_index=True)

    
                v1, v2, v3, v4, v5, v6 = st.columns([0.85, 0.9, 0.8, 1.05, 1.2, 1.05])
                with v1:
                    sel_mesini_v = st.selectbox("Mes Inicio", ["Todos"] + sorted([x for x in df_v12["_Mes_Ini_V"].unique() if x != "Sin fecha"], reverse=True), key="vi_mesini")
                with v2:
                    sel_mesdev_v = st.selectbox("Mes Devengue", ["Todos"] + sorted([x for x in df_v12["Mes.Devengue"].unique() if x and x != "Sin mes"], reverse=True), key="vi_mesdev")
                with v3:
                    sel_dir_v = st.selectbox("Dirección", ["Todas"] + sorted([x for x in df_v12["Dirección"].unique() if x]), key="vi_dir")
                with v4:
                    sel_est_v = st.selectbox("Estado Viático", ["Todos", "⚪ PROGRAMADO", "🟡 SOLICITADO", "🟢 DEVENGADO"], key="vi_est")
                with v5:
                    sel_sit_v = st.selectbox("Situación / Ajuste", [
                        "Todos",
                        "🚨 Descuadres de devengue",
                        "⚠️ Alertas UT / Pendientes",
                        "🔍 Hacer seguimiento (Por devengar)"
                    ], key="vi_sit")
                with v6:
                    sel_per_v = st.selectbox("Persona", ["Todas"] + sorted([x for x in df_v12["Persona"].unique() if x]), key="vi_per")
    
                vib_txt, vib_limp = st.columns([5.2, 0.85])
                with vib_txt:
                    txt_busq_v = st.text_input(
                        "Buscar en Viáticos",
                        placeholder="🔎 Buscar en Viáticos: SIAF, PLLVN, expediente, comisionado o actividad...",
                        key="vi_txt",
                        label_visibility="collapsed"
                    )
                with vib_limp:
                    if st.button("🧹 Limpiar", key="btn_limp_vi", use_container_width=True):
                        for k in ["vi_mesini", "vi_mesdev", "vi_dir", "vi_est", "vi_sit", "vi_per", "vi_txt"]:
                            st.session_state.pop(k, None)
                        st.rerun()
    
                if sel_mesini_v != "Todos":
                    df_v12 = df_v12[df_v12["_Mes_Ini_V"] == sel_mesini_v]
                if sel_mesdev_v != "Todos":
                    df_v12 = df_v12[df_v12["Mes.Devengue"] == sel_mesdev_v]
                if sel_dir_v != "Todas":
                    df_v12 = df_v12[df_v12["Dirección"] == sel_dir_v]
                if sel_est_v != "Todos":
                    df_v12 = df_v12[df_v12["Estado Viático"] == sel_est_v]
                if sel_sit_v == "🚨 Descuadres de devengue":
                    df_v12 = df_v12[df_v12["Situación / Ajuste"].str.startswith("🚨")]
                elif sel_sit_v == "⚠️ Alertas UT / Pendientes":
                    df_v12 = df_v12[df_v12["Situación / Ajuste"].str.startswith("⚠️")]
                elif sel_sit_v == "🔍 Hacer seguimiento (Por devengar)":
                    df_v12 = df_v12[df_v12["Situación / Ajuste"].str.startswith("🔍")]
                if sel_per_v != "Todas":
                    df_v12 = df_v12[df_v12["Persona"] == sel_per_v]
                if txt_busq_v and txt_busq_v.strip():
                    t_v = txt_busq_v.strip().lower()
                    blob_v = df_v12.fillna("").astype(str).agg(" ".join, axis=1).str.lower()
                    df_v12 = df_v12[blob_v.str.contains(re.escape(t_v), na=False)]
    
    
                df_v12 = ordenar_tabla_operativa(df_v12, "Estado Viático", "_DT_Inicio")
    
    
    
                if df_v12.empty:
                    st.info("Sin registros de viáticos para los filtros elegidos.")
                else:
                    cols_vi_show = [
                        "Programa", "Fuente", "Estado Viático", "Situación / Ajuste", "Actividad",
                        "Fecha.Inicio", "Fecha.Fin", "Dirección", "Persona",
                        "SIGA", "CCP", "SIAF", "Exp.Devengado", "Fecha.Devengue",
                        "SIGED.Ubicación", "Importe S/"
                    ]
                    df_vi_tab = df_v12[cols_vi_show].rename(columns={"SIGA": "PLLVN"}).copy()
                    tot_vi = {c: "" for c in df_vi_tab.columns}
                    tot_vi["Programa"] = "TOTAL GENERAL"
                    tot_vi["Importe S/"] = df_vi_tab["Importe S/"].sum()
                    df_vi_tab = pd.concat([df_vi_tab, pd.DataFrame([tot_vi])], ignore_index=True)
    
                    def estilo_vi(row):
                        if str(row["Programa"]) == "TOTAL GENERAL":
                            return ["background-color: #DBEAFE; color: #1E3A8A; font-weight: 800; border-top: 2px solid #93C5FD;"] * len(row)
                        if str(row["Situación / Ajuste"]).startswith("🚨"):
                            return ["background-color: #FEE2E2; color: #991B1B;"] * len(row)
                        if str(row["Situación / Ajuste"]).startswith("⚠️"):
                            return ["background-color: #FEF3C7;"] * len(row)
                        if str(row["Situación / Ajuste"]).startswith("🔍"):
                            return ["background-color: #E0F2FE; color: #0369A1;"] * len(row)
                        return [""] * len(row)
    
    
    
                    df_vi_tab = limpiar_puntos_texto(df_vi_tab, ["Actividad", "PLLVN", "CCP", "SIAF", "Exp.Devengado"])
                    df_vi_tab = formatear_cabeceras_ejecutivas(df_vi_tab)
                    styler_vi = (
                        df_vi_tab.style
                        .format({"Importe S/": "{:,.2f}"})
                        .apply(estilo_vi, axis=1)
                        .set_table_styles([
                            {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.80rem")]},
                            {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "8px 9px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap"), ("text-align", "left !important")]},
                            {"selector": "th:last-child, td:last-child", "props": [("text-align", "right !important"), ("font-weight", "700")]},
                            {"selector": "td", "props": [("padding", "6px 9px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)"), ("white-space", "nowrap")]},
                            {"selector": "td:nth-child(4), td:nth-child(5), td:nth-child(9), td:nth-child(15)", "props": [("white-space", "normal !important"), ("min-width", "145px"), ("max-width", "230px")]}
                        ])
                    )
                    st.caption(f"Mostrando **{len(df_v12):,}** registros detallados de Viáticos (ordenados por Fecha de Inicio descendente)")
                    st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_vi.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)
    
        # =========================================================================
        # PESTAÑA: 🧾 Rendiciones - 6 Estados (Proyectadas / T6 / Retorno al PIM)
        # =========================================================================
        if t_rendiciones is not None:
            # Sensor automático en Presupuesto MEF: alerta si subió PIM o bajó Certificación en Viáticos o Pasajes
            if not df_cons.empty and "EspecificaCompleta" in df_cons.columns:
                mask_vp_mef = df_cons["EspecificaCompleta"].astype(str).str.startswith(("2.3.2.1.2", "2.3.2.1.1"))
                df_mef_vp = df_cons[mask_vp_mef].copy()
                if not df_mef_vp.empty:
                    df_mov_pim = df_mef_vp[(df_mef_vp["Dif_PIM"] > 0.01) | (df_mef_vp["Dif_Certificacion"] < -0.01)].copy()
                    if not df_mov_pim.empty:
                        ult_fechas_pim = sorted(df_mov_pim["Fecha"].unique(), reverse=True)[:3]
                        res_alertas_pim = []
                        for f_p in ult_fechas_pim:
                            sub_p = df_mov_pim[df_mov_pim["Fecha"] == f_p]
                            d_pim_val = sub_p["Dif_PIM"].sum()
                            d_cert_val = sub_p["Dif_Certificacion"].sum()
                            if d_pim_val > 0.01 or d_cert_val < -0.01:
                                res_alertas_pim.append(f"<b>{f_p}</b> (Dif PIM: {d_pim_val:+,.2f} | Dif Cert: {d_cert_val:+,.2f})")
                        if res_alertas_pim:
                            st.markdown(f"""
                            <div style="background-color: #EFF6FF; border-left: 5px solid #2563EB; padding: 10px 14px; border-radius: 10px; margin-bottom: 10px; font-size: 0.86rem; color: #1E3A8A;">
                                📡 <b>Sensor Retorno al PIM (Viáticos/Pasajes en MEF):</b> Se detectaron movimientos recientes en {' ; '.join(res_alertas_pim)}. Verifica si corresponden a rendiciones en estado <i>«🔵 Pagada (Retorno PIM Pendiente)»</i>.
                            </div>
                            """, unsafe_allow_html=True)
    
            if df_gasto is None or df_gasto.empty:
                st.info("Sube o sincroniza el archivo GASTO para visualizar Rendiciones.")
            else:
                df_r12 = df_gasto.copy()
                for c_n in ["Importe.Rendición", "Monto.Dev.", "Monto.Por.Devengar", "Monto.Por.Rendir"]:
                    if c_n not in df_r12.columns:
                        df_r12[c_n] = 0.0
                    df_r12[c_n] = pd.to_numeric(df_r12[c_n], errors="coerce").fillna(0.0)
    
                for c_txt, def_v in [
                    ("Programa", "SIN PROGRAMA"), ("Fuente", "SIN FUENTE"), ("GASTO", "POR DEVENGAR"),
                    ("RENDICIÓN", "SIN RENDICIÓN"), ("Mes.Proceso", ""), ("Estado.De.Retorno.Al.PIM", "Pendiente"),
                    ("Monto.Devuelto", ""), ("Monto.Pag.T6", ""), ("Actividad", ""), ("Persona", ""),
                    ("SIGA", ""), ("SIAF", ""), ("CCP", ""), ("Exp.Solicitud", ""), ("Exp.Devengado", ""), ("Exp.Rendición", "")
                ]:
                    if c_txt not in df_r12.columns:
                        df_r12[c_txt] = def_v
                    df_r12[c_txt] = df_r12[c_txt].fillna("").astype(str).str.strip()
                    if c_txt in ["SIGA", "SIAF", "CCP"]:
                        df_r12[c_txt] = df_r12[c_txt].str.replace(r"\.0$", "", regex=True)
    
                col_gen_r12 = "Genérica" if "Genérica" in df_r12.columns else ("Generica" if "Generica" in df_r12.columns else None)
                if col_gen_r12:
                    s_genr12 = df_r12[col_gen_r12].astype(str).str.lower()
                    mask_r12 = s_genr12.str.contains("viat|viát", na=False) & (~s_genr12.str.contains("practic", na=False))
                else:
                    mask_r12 = (df_r12["Monto.Por.Rendir"].abs() > 0) | (df_r12["Importe.Rendición"].abs() > 0)
                df_r12 = df_r12[mask_r12].copy()
    
    
                dt_ini_r = parsear_fecha_excel_str(df_r12["Fecha.Inicio"]) if "Fecha.Inicio" in df_r12.columns else pd.Series(pd.NaT, index=df_r12.index)
                dt_fin_r = parsear_fecha_excel_str(df_r12["Fecha.Fin"]) if "Fecha.Fin" in df_r12.columns else pd.Series(pd.NaT, index=df_r12.index)
                dt_dev_r = parsear_fecha_excel_str(df_r12["Fecha.Devengue"]) if "Fecha.Devengue" in df_r12.columns else pd.Series(pd.NaT, index=df_r12.index)
                dt_proc_r = parsear_fecha_excel_str(df_r12["Fecha.Proceso"]) if "Fecha.Proceso" in df_r12.columns else pd.Series(pd.NaT, index=df_r12.index)
                dt_mef_r = parsear_fecha_excel_str(df_r12["Fech.PagoMEF"]) if "Fech.PagoMEF" in df_r12.columns else pd.Series(pd.NaT, index=df_r12.index)
    
                df_r12["_DT_Inicio"] = dt_ini_r
                df_r12["_DT_Fin"] = dt_fin_r
                df_r12["_DT_Dev"] = dt_dev_r
                df_r12["Fecha.Inicio"] = dt_ini_r.dt.strftime("%d/%m/%Y").fillna("")
                df_r12["Fecha.Fin"] = dt_fin_r.dt.strftime("%d/%m/%Y").fillna("")
                df_r12["Fecha.Proceso"] = dt_proc_r.dt.strftime("%d/%m/%Y").fillna("")
                df_r12["Fech.PagoMEF"] = dt_mef_r.dt.strftime("%d/%m/%Y").fillna("")
                df_r12["_Mes_Ini_R"] = dt_ini_r.dt.strftime("%m/%Y").fillna("Sin fecha")
                df_r12["Mes.Proceso"] = formatear_mes_anio_gasto(df_r12["Mes.Proceso"], dt_proc_r)
                df_r12["Dirección"] = df_r12.apply(lambda r: resolver_direccion_fila(r, ["Exp.Devengado", "Exp.Solicitud"]), axis=1)
        
                df_pg_r03 = df_pend_gasto[df_pend_gasto["TIPO_GESTION"].astype(str).str.startswith("03.")].copy() if not df_pend_gasto.empty else pd.DataFrame()
    
                def parsear_monto_celda(val):
                    s = str(val).strip().replace(",", "")
                    try:
                        return float(s)
                    except Exception:
                        return None
    
                def evaluar_rendicion_fila(row):
                    siaf_r = str(row.get("SIAF", "")).strip().lstrip("0")
                    pers_r = str(row.get("Persona", "")).strip().lower()
                    sol_r = str(row.get("Exp.Solicitud", "")).strip().upper()
                    dev_r = str(row.get("Exp.Devengado", "")).strip().upper()
                    ren_r = str(row.get("Exp.Rendición", "")).strip().upper()
                    col_gasto_est = str(row.get("GASTO", "")).strip().upper()
                    col_rend_est = str(row.get("RENDICIÓN", "")).strip().upper()
                    fech_mef = str(row.get("Fech.PagoMEF", "")).strip()
                    ret_pim = str(row.get("Estado.De.Retorno.Al.PIM", "")).strip().lower()
    
                    raw_devol = str(row.get("Monto.Devuelto", "")).strip()
                    raw_pagt6 = str(row.get("Monto.Pag.T6", "")).strip()
                    num_devol = parsear_monto_celda(raw_devol)
                    num_pagt6 = parsear_monto_celda(raw_pagt6)
    
                    m_dev = float(row.get("Monto.Dev.", 0.0))
                    m_prend = float(row.get("Monto.Por.Rendir", 0.0))
                    imp_rend = float(row.get("Importe.Rendición", 0.0))
    
                    tiene_exp_dev = dev_r.startswith("202")
                    tiene_exp_ren = ren_r.startswith("202")
                    viatico_devengado = (col_gasto_est == "DEVENGADO" or m_dev > 0.005)
                    pagado_mef = bool(fech_mef) or ("pagado" in raw_devol.lower()) or ("pagad" in col_rend_est.lower())
    
                    # Respaldo numérico para Importe S/ si Importe.Rendición estuviera vacío
                    imp_final = imp_rend if abs(imp_rend) > 0.001 else (
                        num_pagt6 if num_pagt6 is not None else (num_devol if num_devol is not None else m_prend)
                    )
    
                    # Buscar expedientes 03. RENDICIONES en SIGED / Obs aún sin registrar en GASTO
                    hallados_03 = []
                    for cod_ref in [dev_r, sol_r]:
                        if cod_ref.startswith("202") and cod_ref in mapa_info_siged_all:
                            obs_txt = mapa_info_siged_all[cod_ref].get("Obs", "")
                            for cit in extraer_expedientes_en_texto(obs_txt):
                                if cit not in [sol_r, dev_r, ren_r] and cit not in exps_gasto_set:
                                    hallados_03.append(f"Obs: {cit}")
    
                    if not tiene_exp_ren and not df_pg_r03.empty:
                        apellidos = [p for p in pers_r.split() if len(p) > 3]
                        for _, rpg in df_pg_r03.iterrows():
                            exp_pg = str(rpg.get("Número de registro", "")).strip().upper()
                            asunto_pg = str(rpg.get("Asunto", "")).lower()
                            tipo_pg = str(rpg.get("TIPO_GESTION", "")).strip()
                            c_siaf = (siaf_r and len(siaf_r) >= 2 and re.search(rf"siaf[^\d]{{0,8}}0*{re.escape(siaf_r)}\b", asunto_pg))
                            c_pers = (len(apellidos) >= 2 and sum(1 for a in apellidos if a in asunto_pg) >= 2)
                            if c_siaf or c_pers:
                                hallados_03.append(f"{tipo_pg}: {exp_pg}")
                    hallados_unicos = list(dict.fromkeys(hallados_03))
    
                    # Clasificación en los 6 estados + Inconsistencias (cero literal: == 0.0 / != 0.0)
                    hubo_devolucion = (
                        (num_devol is not None and num_devol != 0.0) or
                        (num_pagt6 is not None and num_pagt6 != 0.0) or
                        (imp_rend != 0.0 and tiene_exp_ren)
                    )
                    sin_devolucion_real = (
                        tiene_exp_ren and not hubo_devolucion and m_prend == 0.0
                    )
    
                    inconsistencia = ""
                    if (tiene_exp_ren or pagado_mef or hubo_devolucion) and not viatico_devengado:
                        est_rend = "🚨 INCONSISTENCIA: Rendición sin viático devengado"
                        inconsistencia = "🚨 Rendición/devolución registrada sin viático devengado"
                    elif tiene_exp_ren or pagado_mef:
                        if pagado_mef:
                            if "devuelto" in ret_pim:
                                est_rend = "✅ 6. Pagada y Devuelta al PIM"
                            else:
                                est_rend = "🔵 5. Pagada (Retorno PIM Pendiente)"
                            if fech_mef and ("pagado" not in raw_devol.lower() or "pendiente" in raw_pagt6.lower()):
                                inconsistencia = "⚠️ Tiene Fech.PagoMEF: falta intercambiar T6.Pagado en GASTO"
                        elif sin_devolucion_real:
                            est_rend = "✅ 7. Rendida al 100% (Sin devolución)"
                        elif hubo_devolucion:
                            est_rend = "🟠 4. Devuelto - T6 Pendiente"
                        else:
                            est_rend = "⚠️ Exp. Rendición con saldo por rendir"
                            inconsistencia = f"⚠️ Tiene Exp.Rendición pero queda Por Rendir S/ {m_prend:,.2f}"
                    else:
                        if viatico_devengado:
                            est_rend = "💸 3. Proyectada (Viático Devengado)"
                        elif tiene_exp_dev:
                            est_rend = "⏳ 2. Proyectada (Viático Solicitado)"
                        else:
                            est_rend = "📋 1. Proyectada (Viático Programado)"
    
                    dt_ini_fila = row.get("_DT_Inicio")
                    dt_fin_fila = row.get("_DT_Fin")
                    dt_dev_fila = row.get("_DT_Dev")
                    hoy_lima_d = pd.Timestamp.now(tz="America/Lima").date()
                    dias_hab = calcular_dias_habiles_desde(dt_fin_fila)
                    viaje_culminado = (dias_hab is not None and dias_hab > 0)
    
                    nota_dev_fecha = f" | Dev. {dt_dev_fila.strftime('%d/%m/%Y')}" if (viatico_devengado and pd.notna(dt_dev_fila)) else ""
    
                    if inconsistencia:
                        alerta = inconsistencia
                    elif hallados_unicos:
                        alerta = f"⚠️ Falta registrar Exp.Rendición en GASTO ({' | '.join(hallados_unicos[:2])})"
                    elif not tiene_exp_ren and (viatico_devengado or viaje_culminado or (pd.notna(dt_ini_fila) and hoy_lima_d >= dt_ini_fila.date())):
                        nota_no_dev = " [⚠️ Viático aún fig. Por Devengar en GASTO]" if not viatico_devengado else ""
                        if pd.isna(dt_fin_fila):
                            alerta = f"🔍 Hacer seguimiento: Pendiente de rendición (sin Fecha Fin){nota_dev_fecha}{nota_no_dev}"
                        else:
                            f_fin_d = dt_fin_fila.date()
                            f_ini_d = dt_ini_fila.date() if pd.notna(dt_ini_fila) else f_fin_d
                            if hoy_lima_d < f_ini_d:
                                alerta = f"📅 Viaje programado (inicia el {f_ini_d.strftime('%d/%m/%Y')}){nota_dev_fecha}"
                            elif f_ini_d <= hoy_lima_d < f_fin_d:
                                alerta = f"✈️ En comisión (del {f_ini_d.strftime('%d/%m')} al {f_fin_d.strftime('%d/%m/%Y')} — plazo de 5 d. hábiles inicia al retorno){nota_dev_fecha}"
                            elif hoy_lima_d == f_fin_d:
                                alerta = f"🛬 Retorna HOY ({f_fin_d.strftime('%d/%m/%Y')} — plazo de 5 d. hábiles para rendir viáticos inicia mañana){nota_dev_fecha}"
                            elif dias_hab in (4, 5):
                                aviso_dia = "¡Vence HOY (Día 5 de 5 hábiles)!" if dias_hab == 5 else "¡Vence mañana (Día 4 de 5 hábiles)!"
                                alerta = f"⚠️ Por vencer rendición: {aviso_dia}{nota_dev_fecha}{nota_no_dev}"
                            elif dias_hab > 5:
                                alerta = f"🚨 Plazo vencido: {dias_hab} días hábiles sin rendir (máx. 5){nota_dev_fecha}{nota_no_dev}"
                            else:
                                restan = 5 - dias_hab
                                alerta = f"🔍 Hacer seguimiento: Día {dias_hab} de 5 hábiles (quedan {restan} d. hábiles){nota_dev_fecha}{nota_no_dev}"
                    elif est_rend == "🟠 4. Devuelto - T6 Pendiente":
                        alerta = f"⚠️ Alerta UT: T6 con Exp. {ren_r} pendiente de pago"
                    else:
                        alerta = "✅ OK"
    
                    return pd.Series([est_rend, alerta, imp_final])
    
    
    
    
    
    
                def obtener_ubic_r12(r):
                    for col_e in ["Exp.Rendición", "Exp.Devengado", "Exp.Solicitud"]:
                        cod = str(r.get(col_e, "")).strip().upper()
                        if cod in mapa_info_siged_all and mapa_info_siged_all[cod]["Ubic"]:
                            return mapa_info_siged_all[cod]["Ubic"]
                        if cod in mapa_ua_full and mapa_ua_full[cod]["Ubic"]:
                            return mapa_ua_full[cod]["Ubic"]
                    return str(r.get("Dirección", "")).strip()
    
                df_r12[["Estado Rendición", "Situación / Ajuste", "Importe S/"]] = df_r12.apply(evaluar_rendicion_fila, axis=1)
                df_r12["SIGED.Ubicación"] = df_r12.apply(obtener_ubic_r12, axis=1)
    
    
                r12_1, r12_2, r12_3, r12_4, r12_5, r12_6 = st.columns([0.85, 0.9, 0.8, 1.2, 1.1, 1.05])
                with r12_1:
                    sel_mesini_r = st.selectbox("Mes Inicio", ["Todos"] + sorted([x for x in df_r12["_Mes_Ini_R"].unique() if x != "Sin fecha"], reverse=True), key="re_mesini")
                with r12_2:
                    sel_mesproc_r = st.selectbox("Mes Proceso", ["Todos"] + sorted([x for x in df_r12["Mes.Proceso"].unique() if x and x != "Sin mes"], reverse=True), key="re_mesproc")
                with r12_3:
                    sel_dir_r = st.selectbox("Dirección", ["Todas"] + sorted([x for x in df_r12["Dirección"].unique() if x]), key="re_dir")
                with r12_4:
                    sel_est_r = st.selectbox("Estado Rendición", [
                        "Todos",
                        "🚨 INCONSISTENCIA",
                        "📋 1. Proyectada (Viático Programado)",
                        "⏳ 2. Proyectada (Viático Solicitado)",
                        "💸 3. Proyectada (Viático Devengado)",
                        "🟠 4. Devuelto - T6 Pendiente",
                        "🔵 5. Pagada (Retorno PIM Pendiente)",
                        "✅ 6. Pagada y Devuelta al PIM",
                        "✅ 7. Rendida al 100% (Sin devolución)"
                    ], key="re_est")
                with r12_5:
                    sel_sit_r = st.selectbox("Situación / Ajuste", [
                        "Todos",
                        "🚨 Inconsistencias / Plazo vencido",
                        "⚠️ Por vencer / Ajustes GASTO",
                        "🔍 Hacer seguimiento (En plazo 5 d. hábiles)"
                    ], key="re_sit")
                with r12_6:
                    sel_per_r = st.selectbox("Persona", ["Todas"] + sorted([x for x in df_r12["Persona"].unique() if x]), key="re_per")
    
                reb_txt, reb_limp = st.columns([5.2, 0.85])
                with reb_txt:
                    txt_busq_r = st.text_input(
                        "Buscar en Rendiciones",
                        placeholder="🔎 Buscar en Rendiciones: SIAF, PLLVN, expediente, comisionado o actividad...",
                        key="re_txt",
                        label_visibility="collapsed"
                    )
                with reb_limp:
                    if st.button("🧹 Limpiar", key="btn_limp_re", use_container_width=True):
                        for k in ["re_mesini", "re_mesproc", "re_dir", "re_est", "re_sit", "re_per", "re_txt"]:
                            st.session_state.pop(k, None)
                        st.rerun()
    
                if sel_mesini_r != "Todos":
                    df_r12 = df_r12[df_r12["_Mes_Ini_R"] == sel_mesini_r]
                if sel_mesproc_r != "Todos":
                    df_r12 = df_r12[df_r12["Mes.Proceso"] == sel_mesproc_r]
                if sel_dir_r != "Todas":
                    df_r12 = df_r12[df_r12["Dirección"] == sel_dir_r]
                if sel_est_r == "🚨 INCONSISTENCIA":
                    df_r12 = df_r12[df_r12["Estado Rendición"].str.startswith("🚨")]
                elif sel_est_r != "Todos":
                    df_r12 = df_r12[df_r12["Estado Rendición"] == sel_est_r]
                if sel_sit_r == "🚨 Inconsistencias / Plazo vencido":
                    df_r12 = df_r12[df_r12["Situación / Ajuste"].str.startswith("🚨")]
                elif sel_sit_r == "⚠️ Por vencer / Ajustes GASTO":
                    df_r12 = df_r12[df_r12["Situación / Ajuste"].str.startswith("⚠️")]
                elif sel_sit_r == "🔍 Hacer seguimiento (En plazo 5 d. hábiles)":
                    df_r12 = df_r12[df_r12["Situación / Ajuste"].str.startswith("🔍")]
                if sel_per_r != "Todas":
                    df_r12 = df_r12[df_r12["Persona"] == sel_per_r]
                if txt_busq_r and txt_busq_r.strip():
                    t_r = txt_busq_r.strip().lower()
                    blob_r = df_r12.fillna("").astype(str).agg(" ".join, axis=1).str.lower()
                    df_r12 = df_r12[blob_r.str.contains(re.escape(t_r), na=False)]
    
    
                def prioridad_orden_rend(row):
                    sit = str(row.get("Situación / Ajuste", ""))
                    est = str(row.get("Estado Rendición", ""))
                    if sit.startswith("🚨") or est.startswith("🚨"):
                        return 0
                    if sit.startswith("⚠️"):
                        return 1
                    if sit.startswith("🔍"):
                        return 2
                    m_num = re.search(r"\b([1-7])\.", est)
                    return int(m_num.group(1)) + 2 if m_num else 99
    
    
                df_r12["_Prio_R"] = df_r12.apply(prioridad_orden_rend, axis=1)
                df_r12 = df_r12.sort_values(
                    by=["_Prio_R", "_DT_Inicio", "SIAF"],
                    ascending=[True, False, False],
                    na_position="last"
                ).drop(columns=["_Prio_R"])
    
    
                if df_r12.empty:
                    st.info("Sin registros de rendiciones para los filtros elegidos.")
                else:
                    df_r12["Fecha.Proceso"] = df_r12["Fech.PagoMEF"].where(df_r12["Fech.PagoMEF"] != "", df_r12["Fecha.Proceso"])
    
                    def _limp_celda_re(val):
                        return re.sub(
                            r"(?<=[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9])\.(?=[A-Za-zÁÉÍÓÚÜÑáéíóúüñ])",
                            " ",
                            str(val or "").replace("No.Aplica", "No Aplica")
                        ).strip()

                    def _fmt_siged_re(r):
                        ren_v = _limp_celda_re(r.get("Exp.Rendición", ""))
                        dev_v = _limp_celda_re(r.get("Exp.Devengado", ""))
                        sit_v = str(r.get("Situación / Ajuste", ""))
                        estilo_sub = "color:#0C4A6E;" if sit_v.startswith("🔍") else "opacity:0.68;"
                        if ren_v and dev_v and ren_v != dev_v:
                            return (
                                f"{ren_v}<br>"
                                f"<span style='font-style:italic; font-size:0.72rem; {estilo_sub}'>"
                                f"(Dev.: {dev_v})</span>"
                            )
                        if ren_v and dev_v == ren_v:
                            return (
                                f"{ren_v}<br>"
                                f"<span style='font-style:italic; font-size:0.72rem; color:#B45309;'>"
                                f"(Dev.: mismo expediente)</span>"
                            )
                        if ren_v and not dev_v:
                            return (
                                f"{ren_v}<br>"
                                f"<span style='font-style:italic; font-size:0.72rem; color:#B45309;'>"
                                f"(Dev.: sin registrar)</span>"
                            )
                        return ren_v or dev_v


                    df_re_tab = df_r12.copy()
                    df_re_tab["SIGED"] = df_re_tab.apply(_fmt_siged_re, axis=1)

                    cols_re_show = [
                        "Programa", "Fuente", "Estado Rendición", "Situación / Ajuste", "Actividad",
                        "Fecha.Inicio", "Fecha.Fin", "Dirección", "Persona",
                        "SIGA", "CCP", "SIAF", "SIGED",
                        "Fecha.Proceso", "Estado.De.Retorno.Al.PIM",
                        "SIGED.Ubicación", "Importe S/"
                    ]
                    df_re_tab = df_re_tab[cols_re_show].rename(columns={"SIGA": "PLLVN"}).copy()
                    tot_re = {c: "" for c in df_re_tab.columns}
                    tot_re["Programa"] = "TOTAL GENERAL"
                    tot_re["Importe S/"] = df_re_tab["Importe S/"].sum()
                    df_re_tab = pd.concat([df_re_tab, pd.DataFrame([tot_re])], ignore_index=True)

                    def estilo_re(row):
                        if str(row["Programa"]) == "TOTAL GENERAL":
                            return ["background-color: #DBEAFE; color: #1E3A8A; font-weight: 800; border-top: 2px solid #93C5FD;"] * len(row)
                        if str(row["Situación / Ajuste"]).startswith("🚨"):
                            return ["background-color: #FEE2E2; color: #991B1B;"] * len(row)
                        if str(row["Situación / Ajuste"]).startswith("⚠️"):
                            return ["background-color: #FEF3C7;"] * len(row)
                        if str(row["Situación / Ajuste"]).startswith("🔍"):
                            return ["background-color: #E0F2FE; color: #0369A1;"] * len(row)
                        return [""] * len(row)

                    df_re_tab = limpiar_puntos_texto(df_re_tab, ["Actividad", "PLLVN", "CCP", "SIAF"])
                    df_re_tab = formatear_cabeceras_ejecutivas(df_re_tab)
                    styler_re = (
                        df_re_tab.style
                        .format({"Importe S/": "{:,.2f}"})
                        .apply(estilo_re, axis=1)
                        .set_table_styles([
                            {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.80rem")]},
                            {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "8px 9px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap"), ("text-align", "left !important")]},
                            {"selector": "th:last-child, td:last-child", "props": [("text-align", "right !important"), ("font-weight", "700")]},
                            {"selector": "td", "props": [("padding", "6px 9px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)"), ("white-space", "nowrap")]},
                            {"selector": "td:nth-child(3), td:nth-child(4), td:nth-child(5), td:nth-child(9), td:nth-child(16)", "props": [("white-space", "normal !important"), ("min-width", "145px"), ("max-width", "235px")]},
                            {"selector": "td:nth-child(13)", "props": [("white-space", "nowrap !important"), ("line-height", "1.35")]}
                        ])
                    )

                    st.caption(f"Mostrando **{len(df_r12):,}** registros detallados de Rendiciones (ordenados por Fecha de Inicio descendente)")
                    st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_re.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)
    
        # =========================================================================
        # PESTAÑA: 🛡️ Bitácora Observaciones (Historial Normativo y Mejora Continua)
        # =========================================================================
        if t_bitacora_obs is not None:
            st.markdown("##### 🛡️ Bitácora de Observaciones Normativas (Directiva GAF-ARF-DI002)")
            st.caption("Historial de cierre y control preventivo de plazos en **Viáticos** (solicitud y oportunidad de devengue) y **Rendiciones** (días hábiles de presentación post-comisión).")
    
            hallazgos_bit = []
    
            if df_gasto is not None and not df_gasto.empty:
                df_bg = df_gasto.copy()
                for c_nb in ["Importe.Devengue", "Monto.Dev.", "Monto.Por.Devengar", "Importe.Rendición", "Monto.Devuelto", "Monto.Por.Rendir"]:
                    if c_nb not in df_bg.columns:
                        df_bg[c_nb] = 0.0
                    df_bg[c_nb] = pd.to_numeric(df_bg[c_nb], errors="coerce").fillna(0.0)
    
                m_imp_b0 = df_bg["Importe.Devengue"].abs() <= 0.001
                df_bg.loc[m_imp_b0, "Importe.Devengue"] = df_bg.loc[m_imp_b0, "Monto.Dev."] + df_bg.loc[m_imp_b0, "Monto.Por.Devengar"]
    
                for c_tb in ["GASTO", "RENDICIÓN", "Persona", "SIAF", "Exp.Solicitud", "Exp.Devengado", "Exp.Rendición", "Fecha.Proceso", "Estado.De.Retorno.Al.PIM"]:
                    if c_tb not in df_bg.columns:
                        df_bg[c_tb] = ""
                    df_bg[c_tb] = df_bg[c_tb].fillna("").astype(str).str.strip()
                    if c_tb == "SIAF":
                        df_bg[c_tb] = df_bg[c_tb].str.replace(r"\.0$", "", regex=True)
    
                col_gen_b = "Genérica" if "Genérica" in df_bg.columns else ("Generica" if "Generica" in df_bg.columns else None)
                if col_gen_b:
                    s_gb = df_bg[col_gen_b].astype(str).str.lower()
                    df_bg = df_bg[s_gb.str.contains("viat|viát", na=False) & (~s_gb.str.contains("practic", na=False))].copy()
                else:
                    df_bg = df_bg[(df_bg["Monto.Por.Rendir"].abs() > 0) | (df_bg["Monto.Devuelto"].abs() > 0)].copy()
    
                if not df_bg.empty:
                    dt_ini_b = parsear_fecha_excel_str(df_bg["Fecha.Inicio"]) if "Fecha.Inicio" in df_bg.columns else pd.Series(pd.NaT, index=df_bg.index)
                    dt_fin_b = parsear_fecha_excel_str(df_bg["Fecha.Fin"]) if "Fecha.Fin" in df_bg.columns else pd.Series(pd.NaT, index=df_bg.index)
                    dt_dev_b = parsear_fecha_excel_str(df_bg["Fecha.Devengue"]) if "Fecha.Devengue" in df_bg.columns else pd.Series(pd.NaT, index=df_bg.index)
                    dt_proc_b = parsear_fecha_excel_str(df_bg["Fecha.Proceso"]) if "Fecha.Proceso" in df_bg.columns else pd.Series(pd.NaT, index=df_bg.index)
                    col_f_tram_b = next((c for c in df_bg.columns if any(k in c.lower() for k in ["fecha.tram", "fecha.trám", "fecha.sol", "fech.sol", "fech.tram"])), None)
                    dt_tram_b = parsear_fecha_excel_str(df_bg[col_f_tram_b]) if col_f_tram_b else pd.Series(pd.NaT, index=df_bg.index)
    
                    mapa_fcrea_b = {}
                    if not df_siged.empty and "Número de registro" in df_siged.columns and "Fecha_Creacion_DT" in df_siged.columns:
                        mapa_fcrea_b = df_siged.drop_duplicates("Número de registro").set_index("Número de registro")["Fecha_Creacion_DT"].to_dict()
    
                    hoy_lima_b = pd.Timestamp.now(tz="America/Lima").date()
                    for idx_b, rb in df_bg.iterrows():
                        dir_b = resolver_direccion_fila(rb, ["Exp.Devengado", "Exp.Solicitud"])
                        per_b = rb["Persona"]
                        siaf_b = rb["SIAF"]
                        sol_b = rb["Exp.Solicitud"].upper()
                        dev_b = rb["Exp.Devengado"].upper()
                        ren_b = rb["Exp.Rendición"].upper()
                        exp_viat_b = dev_b or sol_b
                        exp_rend_b = ren_b or dev_b or sol_b
                        imp_viat_b = float(rb["Importe.Devengue"])
                        imp_rend_b = float(rb["Importe.Rendición"]) if abs(float(rb["Importe.Rendición"])) > 0.001 else float(rb["Monto.Por.Rendir"])
    
                        di = dt_ini_b.loc[idx_b]
                        dfi = dt_fin_b.loc[idx_b]
                        ddv = dt_dev_b.loc[idx_b]
                        dpr = dt_proc_b.loc[idx_b]
                        f_ini_txt = di.strftime("%d/%m/%Y") if pd.notna(di) else ""
                        f_fin_txt = dfi.strftime("%d/%m/%Y") if pd.notna(dfi) else ""
                        rango_b = f"{f_ini_txt} al {f_fin_txt}".strip(" al")
    
                        obs_sol_b = ""
                        dt_sol_b = mapa_fcrea_b.get(sol_b) or mapa_fcrea_b.get(dev_b) or dt_tram_b.loc[idx_b]
                        if pd.notna(di):
                            fi_d = di.date()
                            if pd.notna(dt_sol_b):
                                fs_d = dt_sol_b.date()
                                d_ant = int(np.busday_count(fs_d, fi_d)) if fi_d >= fs_d else -int(np.busday_count(fi_d, fs_d))
                                if d_ant < 10:
                                    obs_sol_b = f"Incumple Num. 7.1.1.2 Dir. GAF-ARF-DI002: Solicitado con {d_ant} d. hábiles (el {fs_d.strftime('%d/%m/%Y')}, mín. 10)"
                                    sev_b = "⚠️ OBSERVABLE"
                            elif not dev_b.startswith("202") and not sol_b.startswith("202"):
                                d_rest = int(np.busday_count(hoy_lima_b, fi_d)) if fi_d >= hoy_lima_b else -int(np.busday_count(fi_d, hoy_lima_b))
                                if d_rest < 0:
                                    obs_sol_b = f"Incumple Num. 7.1.1.2 Dir. GAF-ARF-DI002: Viaje ya inició ({fi_d.strftime('%d/%m/%Y')}) sin solicitud registrada"
                                    sev_b = "🚨 CRÍTICO"
                                elif d_rest < 10:
                                    obs_sol_b = f"URGENTE Num. 7.1.1.2 Dir. GAF-ARF-DI002: Quedan {d_rest} d. hábiles para viaje ({fi_d.strftime('%d/%m/%Y')}) sin solicitud (mín. 10)"
                                    sev_b = "🚨 CRÍTICO"
    
                        if obs_sol_b:
                            hallazgos_bit.append({
                                "Concepto": "🧳 Viáticos",
                                "Severidad": sev_b,
                                "Base Normativa": "Num. 7.1.1.2 (Anticipación mín. 10 d. hábiles)",
                                "Dirección": dir_b,
                                "SIAF": siaf_b,
                                "Exp. SIGED": exp_viat_b,
                                "Comisionado": per_b,
                                "Periodo / Hito": rango_b,
                                "Detalle del Desvío": obs_sol_b,
                                "Oportunidad de Mejora": "Presentar solicitud de viáticos a OAF con mínimo 10 días hábiles de anticipación (o adjuntar autorización de urgencia Num. 8.7).",
                                "Importe S/": imp_viat_b
                            })
    
                        if rb["GASTO"].upper() == "DEVENGADO" and pd.notna(ddv) and pd.notna(dfi):
                            fd_d, ff_d = ddv.date(), dfi.date()
                            fi_d = di.date() if pd.notna(di) else ff_d
                            causa_b = " (originado por solicitud < 10 d. hábiles)" if obs_sol_b else " (solicitado a tiempo — demora en trámite interno)"
                            if fd_d == ff_d:
                                hallazgos_bit.append({
                                    "Concepto": "🧳 Viáticos",
                                    "Severidad": "⛔ GRAVE",
                                    "Base Normativa": "Num. 4.8, 6.2 y 7.1.3.5 (Asignación previa al viaje)",
                                    "Dirección": dir_b,
                                    "SIAF": siaf_b,
                                    "Exp. SIGED": exp_viat_b,
                                    "Comisionado": per_b,
                                    "Periodo / Hito": rango_b,
                                    "Detalle del Desvío": f"Viático devengado el último día de la comisión ({fd_d.strftime('%d/%m/%Y')}){causa_b}.",
                                    "Oportunidad de Mejora": "Asegurar el devengue y abono (Num. 7.1.3.4–7.1.3.5) antes del inicio del desplazamiento para evitar reembolsos encubiertos.",
                                    "Importe S/": imp_viat_b
                                })
                            elif fd_d > ff_d:
                                hallazgos_bit.append({
                                    "Concepto": "🧳 Viáticos",
                                    "Severidad": "⛔ GRAVE",
                                    "Base Normativa": "Num. 4.8, 6.2 y 8.6 (Devengue post-comisión)",
                                    "Dirección": dir_b,
                                    "SIAF": siaf_b,
                                    "Exp. SIGED": exp_viat_b,
                                    "Comisionado": per_b,
                                    "Periodo / Hito": rango_b,
                                    "Detalle del Desvío": f"Viático devengado en regularización ({fd_d.strftime('%d/%m/%Y')}) después de culminar el viaje ({ff_d.strftime('%d/%m/%Y')}){causa_b}.",
                                    "Oportunidad de Mejora": "Evitar comisiones sin provisión previa de fondos; aplicar estrictamente los plazos de programación.",
                                    "Importe S/": imp_viat_b
                                })
                            elif fi_d <= fd_d < ff_d:
                                hallazgos_bit.append({
                                    "Concepto": "🧳 Viáticos",
                                    "Severidad": "🚨 CRÍTICO",
                                    "Base Normativa": "Num. 4.8, 6.2 y 6.10 (Devengue con viaje iniciado)",
                                    "Dirección": dir_b,
                                    "SIAF": siaf_b,
                                    "Exp. SIGED": exp_viat_b,
                                    "Comisionado": per_b,
                                    "Periodo / Hito": rango_b,
                                    "Detalle del Desvío": f"Viático devengado el {fd_d.strftime('%d/%m/%Y')} cuando la comisión ya había iniciado ({fi_d.strftime('%d/%m/%Y')}){causa_b}.",
                                    "Oportunidad de Mejora": "Anticipar la gestión de CCP y giro ante UC/UT antes de la partida del comisionado.",
                                    "Importe S/": imp_viat_b
                                })

                        if ren_b.startswith("202") and pd.notna(dfi):
                            dt_pr = mapa_fcrea_b.get(ren_b)
                            if pd.notna(dt_pr):
                                ff_d, fp_d = dfi.date(), dt_pr.date()
                                d_dem = int(np.busday_count(ff_d, fp_d)) if fp_d > ff_d else 0
                                if d_dem > 5:
                                    hallazgos_bit.append({
                                        "Concepto": "🧾 Rendiciones",
                                        "Severidad": "⚠️ OBSERVABLE",
                                        "Base Normativa": "Num. 7.1.4.1 (Plazo máx. 5 d. hábiles post-retorno)",
                                        "Dirección": dir_b,
                                        "SIAF": siaf_b,
                                        "Exp. SIGED": ren_b,
                                        "Comisionado": per_b,
                                        "Periodo / Hito": f"Fin: {f_fin_txt} → Rendido: {fp_d.strftime('%d/%m/%Y')}",
                                        "Detalle del Desvío": f"Rendición presentada fuera de plazo: se rindió al día {d_dem} hábil ({d_dem - 5} d. hábiles de exceso sobre el máx. de 5).",
                                        "Oportunidad de Mejora": "Reforzar alertas preventivas al día 3 hábil post-retorno para asegurar la presentación dentro de los 5 días hábiles.",
                                        "Importe S/": imp_rend_b
                                    })
                        elif not ren_b.startswith("202") and pd.notna(dfi):
                            d_hab_b = calcular_dias_habiles_desde(dfi)
                            if d_hab_b is not None and d_hab_b > 5:
                                hallazgos_bit.append({
                                    "Concepto": "🧾 Rendiciones",
                                    "Severidad": "🚨 CRÍTICO",
                                    "Base Normativa": "Num. 7.1.4.1 y 6.5 (Rendición vencida pendiente)",
                                    "Dirección": dir_b,
                                    "SIAF": siaf_b,
                                    "Exp. SIGED": exp_rend_b,
                                    "Comisionado": per_b,
                                    "Periodo / Hito": rango_b,
                                    "Detalle del Desvío": f"Plazo vencido: {d_hab_b} días hábiles sin rendir (máx. 5).",
                                    "Oportunidad de Mejora": "Exigir presentación inmediata de rendición (Num. 6.5: restringe nuevas comisiones con rendiciones pendientes).",
                                    "Importe S/": imp_rend_b
                                })
    
                        if "pagad" in rb["RENDICIÓN"].lower() and "devuelto" not in rb["Estado.De.Retorno.Al.PIM"].lower():
                            hallazgos_bit.append({
                                "Concepto": "🧾 Rendiciones",
                                "Severidad": "🔵 SEGUIMIENTO",
                                "Base Normativa": "Control Presupuestal (Rebaja / Retorno al PIM)",
                                "Dirección": dir_b,
                                "SIAF": siaf_b,
                                "Exp. SIGED": exp_rend_b,
                                "Comisionado": per_b,
                                "Periodo / Hito": dpr.strftime("%d/%m/%Y") if pd.notna(dpr) else "",
                                "Detalle del Desvío": "Devolución T6 pagada en SIAF, pendiente de rebaja/incorporación en PIM.",
                                "Oportunidad de Mejora": "Coordinar con OPPM la habilitación del saldo devuelto al PIM de la Dirección.",
                                "Importe S/": imp_rend_b
                            })
    
            
    
            if not hallazgos_bit:
                st.success("🌟 ¡Excelente gestión! No se registran observaciones normativas abiertas en la bitácora.")
            else:
                df_bit = pd.DataFrame(hallazgos_bit)
                df_bit["_Fecha_Ord"] = pd.to_datetime(
                    df_bit["Periodo / Hito"].astype(str).str.findall(r"\d{2}/\d{2}/\d{4}").str[-1],
                    format="%d/%m/%Y",
                    errors="coerce"
                )
                mapa_sev_ord = {"⛔ GRAVE": 0, "🚨 CRÍTICO": 1, "⚠️ OBSERVABLE": 2, "🔵 SEGUIMIENTO": 3}
                df_bit["_Sev_Ord"] = df_bit["Severidad"].map(mapa_sev_ord).fillna(9)
                df_bit = df_bit.sort_values(
                    by=["_Fecha_Ord", "_Sev_Ord", "SIAF"],
                    ascending=[False, True, False],
                    na_position="last"
                ).drop(columns=["_Fecha_Ord", "_Sev_Ord"]).reset_index(drop=True)

                b_c1, b_c2, b_c3, b_c4 = st.columns([0.95, 0.9, 1.35, 1.05])
                with b_c1:
                    sel_con_bit = st.selectbox("Concepto", ["Todos", "🧳 Viáticos", "🧾 Rendiciones"], key="bit_con")
                with b_c2:
                    sel_dir_bit = st.selectbox("Dirección", ["Todas"] + sorted([x for x in df_bit["Dirección"].unique() if x]), key="bit_dir")
                with b_c3:
                    sel_cat_bit = st.selectbox("Base Normativa", ["Todas"] + sorted(df_bit["Base Normativa"].unique().tolist()), key="bit_cat")
                with b_c4:
                    sel_sev_bit = st.selectbox("Severidad", ["Todas", "⛔ GRAVE", "🚨 CRÍTICO", "⚠️ OBSERVABLE", "🔵 SEGUIMIENTO"], key="bit_sev")

                if sel_con_bit != "Todos":
                    df_bit = df_bit[df_bit["Concepto"] == sel_con_bit]
                if sel_dir_bit != "Todas":
                    df_bit = df_bit[df_bit["Dirección"] == sel_dir_bit]
                if sel_cat_bit != "Todas":
                    df_bit = df_bit[df_bit["Base Normativa"] == sel_cat_bit]
                if sel_sev_bit != "Todas":
                    df_bit = df_bit[df_bit["Severidad"] == sel_sev_bit]

    
                n_grave = int((df_bit["Severidad"] == "⛔ GRAVE").sum())
                n_crit = int((df_bit["Severidad"] == "🚨 CRÍTICO").sum())
                n_obs = int((df_bit["Severidad"] == "⚠️ OBSERVABLE").sum())
                n_seg = int((df_bit["Severidad"] == "🔵 SEGUIMIENTO").sum())

                st.markdown(f"""
                <div style="display: flex; flex-wrap: wrap; gap: 10px; margin: 6px 0 12px 0;">
                    <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #3B82F6; border-radius: 14px; padding: 10px 14px;">
                        <div style="font-size: 0.78rem; opacity: 0.8;">Total Hallazgos</div>
                        <div style="font-size: 1.25rem; font-weight: 800;">{len(df_bit):,}</div>
                    </div>
                    <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #7F1D1D; border-radius: 14px; padding: 10px 14px;">
                        <div style="font-size: 0.78rem; opacity: 0.8;">⛔ Graves</div>
                        <div style="font-size: 1.25rem; font-weight: 800; color: #7F1D1D;">{n_grave:,}</div>
                    </div>
                    <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #EF4444; border-radius: 14px; padding: 10px 14px;">
                        <div style="font-size: 0.78rem; opacity: 0.8;">🚨 Casos Críticos</div>
                        <div style="font-size: 1.25rem; font-weight: 800; color: #DC2626;">{n_crit:,}</div>
                    </div>
                    <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #F59E0B; border-radius: 14px; padding: 10px 14px;">
                        <div style="font-size: 0.78rem; opacity: 0.8;">⚠️ Observables</div>
                        <div style="font-size: 1.25rem; font-weight: 800; color: #D97706;">{n_obs:,}</div>
                    </div>
                    <div style="flex: 1 1 auto; background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.15); border-top: 4px solid #2563EB; border-radius: 14px; padding: 10px 14px;">
                        <div style="font-size: 0.78rem; opacity: 0.8;">🔵 Retorno PIM / Seg.</div>
                        <div style="font-size: 1.25rem; font-weight: 800; color: #1D4ED8;">{n_seg:,}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                def _estilo_bit(row):
                    sv = str(row["Severidad"])
                    if sv.startswith("⛔"):
                        return ["background-color: #FEE2E2; font-weight: 600;"] * len(row)
                    if sv.startswith("🚨"):
                        return ["background-color: #FEF2F2;"] * len(row)
                    if sv.startswith("⚠️"):
                        return ["background-color: #FFFBEB;"] * len(row)
                    return [""] * len(row)

    
                styler_bit = (
                    df_bit.style
                    .format({"Importe S/": "{:,.2f}"})
                    .apply(_estilo_bit, axis=1)
                    .set_table_styles([
                        {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.80rem")]},
                        {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "8px 9px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap"), ("text-align", "left !important")]},
                        {"selector": "th:last-child, td:last-child", "props": [("text-align", "right !important"), ("font-weight", "700")]},
                        {"selector": "td", "props": [("padding", "6px 9px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)"), ("vertical-align", "top"), ("white-space", "nowrap")]},
                        {"selector": "td:nth-child(3), td:nth-child(7), td:nth-child(9), td:nth-child(10)", "props": [("white-space", "normal !important"), ("min-width", "160px"), ("max-width", "260px")]}
                    ])
                )
                st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_bit.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)
    
        
        
        # =========================================================================
        # PESTAÑAS DINÁMICAS POR GENÉRICA (RESTO DE RUBROS EN GASTO)
        # =========================================================================
        for idx_g, (nom_gen, tab_gen_obj) in enumerate(tabs_otras_genericas):
            if tab_gen_obj is not None:
                df_og = df_gasto[df_gasto[col_gen_dyn].fillna("").astype(str).str.strip() == nom_gen].copy()
                for c_n in ["Importe.Devengue", "Monto.Dev.", "Monto.Por.Devengar"]:
                    if c_n not in df_og.columns:
                        df_og[c_n] = 0.0
                    df_og[c_n] = pd.to_numeric(df_og[c_n], errors="coerce").fillna(0.0)
    
                mask_imp_og = df_og["Importe.Devengue"].abs() <= 0.001
                df_og.loc[mask_imp_og, "Importe.Devengue"] = df_og.loc[mask_imp_og, "Monto.Dev."] + df_og.loc[mask_imp_og, "Monto.Por.Devengar"]
    
                for c_txt, def_v in [
                    ("Programa", "SIN PROGRAMA"), ("Fuente", "SIN FUENTE"), ("GASTO", "POR DEVENGAR"),
                    ("Mes.Devengue", ""), ("Actividad", ""), ("Detalle", ""), ("Concepto", ""),
                    ("Persona", ""), ("SIGA", ""), ("SIAF", ""), ("CCP", ""), ("OS", ""),
                    ("Exp.Solicitud", ""), ("Exp.Revisión.TDR", ""), ("Exp.Trámite.Presupuestal", ""),
                    ("Exp.Devengado", ""), ("Exp.Dev.De.Ref.1", ""), ("Exp.Dev.De.Ref.2", "")
                ]:
                    if c_txt not in df_og.columns:
                        df_og[c_txt] = def_v
                    df_og[c_txt] = df_og[c_txt].fillna("").astype(str).str.strip()
                    if c_txt in ["SIGA", "SIAF", "CCP"]:
                        df_og[c_txt] = df_og[c_txt].str.replace(r"\.0$", "", regex=True)
    
                # Usar Detalle o Concepto como respaldo si Actividad está vacía
                df_og["Actividad"] = df_og["Actividad"].where(df_og["Actividad"] != "", df_og["Detalle"].where(df_og["Detalle"] != "", df_og["Concepto"]))
    
                # Unificar expediente de solicitud/inicio (Solicitud -> TDR -> Trámite Presupuestal)
                df_og["Exp_Tramite_Ini"] = df_og["Exp.Solicitud"].where(
                    df_og["Exp.Solicitud"].str.startswith("202"),
                    df_og["Exp.Revisión.TDR"].where(df_og["Exp.Revisión.TDR"].str.startswith("202"), df_og["Exp.Trámite.Presupuestal"])
                )
    
                dt_dev_og = parsear_fecha_excel_str(df_og["Fecha.Devengue"]) if "Fecha.Devengue" in df_og.columns else pd.Series(pd.NaT, index=df_og.index)
                df_og["_DT_Dev"] = dt_dev_og
                df_og["Fecha.Devengue"] = dt_dev_og.dt.strftime("%d/%m/%Y").fillna("")
                df_og["Mes.Devengue"] = formatear_mes_anio_gasto(df_og["Mes.Devengue"], dt_dev_og)
                df_og["Dirección"] = df_og.apply(lambda r: resolver_direccion_fila(r, ["Exp.Devengado", "Exp_Tramite_Ini"]), axis=1)
    
                es_tab_practic = "practic" in nom_gen.lower()
                mapa_mes_txt_pr = {
                    "01": "enero", "02": "febrero", "03": "marzo", "04": "abril",
                    "05": "mayo", "06": "junio", "07": "julio", "08": "agosto",
                    "09": "setiembre|septiembre", "10": "octubre", "11": "noviembre", "12": "diciembre"
                }
                df_orh_planillas = pd.DataFrame()
                if es_tab_practic and not df_ua_full.empty:
                    as_u = df_ua_full.get("Asunto", pd.Series("", index=df_ua_full.index)).fillna("").astype(str).str.lower()
                    df_orh_planillas = df_ua_full[
                        as_u.str.contains("practic|formativ|subvenc", na=False)
                        & as_u.str.contains("planill|pago|subvenc|abono|deveng|propina|estipend", na=False)
                    ].copy()

                def _sugerir_exp_practicante(row_p):
                    if df_orh_planillas.empty:
                        return ""
                    conectores_pr = {"de", "del", "la", "las", "el", "los", "en", "por", "para", "y", "a", "al", "correspondiente"}
                    partes_m = str(row_p.get("Mes.Devengue", "")).split("/")
                    mm = partes_m[0].strip().zfill(2)
                    anio_f = partes_m[1].strip()[:4] if (len(partes_m) > 1 and partes_m[1].strip()[:4].isdigit()) else str(datetime.now().year)
                    pat_mes = mapa_mes_txt_pr.get(mm, "")
                    meses_ok_set = set(pat_mes.split("|")) if pat_mes else set()
                    apellidos_p = [w.lower() for w in str(row_p.get("Persona", "")).split() if len(w) > 3]
                    cands = []
                    for _, ro in df_orh_planillas.iterrows():
                        cod_o = str(ro.get("Número de registro", "")).strip().upper()
                        asu_o = str(ro.get("Asunto", "")).lower()
                        ok_mes = bool(pat_mes and re.search(pat_mes, asu_o))
                        ok_nom = (len(apellidos_p) >= 2 and sum(1 for a in apellidos_p if a in asu_o) >= 2)
                        if ok_nom or (ok_mes and "planill" in asu_o):
                            tokens_sig = [t for t in re.findall(r"[a-záéíóúüñ0-9]+", asu_o) if t not in conectores_pr]
                            extras = [
                                t for t in tokens_sig
                                if not t.startswith("planill")
                                and not t.startswith("practic")
                                and t not in meses_ok_set
                                and t != anio_f
                            ]
                            tiene_4_nucleo = (
                                ("planill" in asu_o)
                                and ("practic" in asu_o)
                                and ok_mes
                                and (anio_f in asu_o)
                            )
                            tier = 0 if tiene_4_nucleo else 1
                            cands.append((tier, len(extras), cod_o))
                    if not cands:
                        return ""
                    cands.sort(key=lambda x: (x[0], x[1], x[2]))
                    unicos = list(dict.fromkeys(cod for _, _, cod in cands if cod.startswith("202")))
                    return " | ".join(unicos)


                est_og_list, alerta_og_list, ubic_og_list, exp_dev_og_list = [], [], [], []
                for _, r in df_og.iterrows():
                    col_gasto_est = str(r.get("GASTO", "")).strip().upper()
                    dev_r = str(r.get("Exp.Devengado", "")).strip().upper()
                    ini_r = str(r.get("Exp_Tramite_Ini", "")).strip().upper()
                    m_dev = float(r.get("Monto.Dev.", 0.0))
                    m_pdev = float(r.get("Monto.Por.Devengar", 0.0))

                    tiene_exp_dev = dev_r.startswith("202")
                    tiene_exp_ini = ini_r.startswith("202")
                    exp_pr_sug = _sugerir_exp_practicante(r) if (es_tab_practic and not tiene_exp_dev) else ""
                    lista_sugs = [x for x in exp_pr_sug.split(" | ") if x] if exp_pr_sug else []
                    auto_asignado = lista_sugs[0] if (1 <= len(lista_sugs) <= 3) else ""
                    excede_tres = exp_pr_sug if len(lista_sugs) > 3 else ""

                    principal_dev = dev_r if tiene_exp_dev else (auto_asignado if auto_asignado else dev_r)
                    if tiene_exp_dev:
                        refs_extra = [
                            str(r.get(c_ref, "")).strip().upper()
                            for c_ref in ("Exp.Dev.De.Ref.1", "Exp.Dev.De.Ref.2")
                            if str(r.get(c_ref, "")).strip().upper().startswith("202")
                        ]
                    elif auto_asignado:
                        refs_extra = lista_sugs[1:3]
                    else:
                        refs_extra = []
                    refs_extra = [x for x in dict.fromkeys(refs_extra) if x != principal_dev]
                    dev_mostrar = (
                        f"{principal_dev}<br><span style='font-style:italic; font-size:0.72rem; opacity:0.68;'>(Ref.: {', '.join(refs_extra)})</span>"
                        if (principal_dev and refs_extra) else principal_dev
                    )
                    exp_dev_og_list.append(dev_mostrar)


                    cod_ub = dev_r if tiene_exp_dev else (auto_asignado if auto_asignado else ini_r)
                    u_txt = mapa_info_siged_all.get(cod_ub, {}).get("Ubic") or mapa_ua_full.get(cod_ub, {}).get("Ubic") or r["Dirección"]
                    ubic_og_list.append(u_txt)

                    if col_gasto_est == "DEVENGADO" or m_dev > 0.005:
                        est_og_list.append("🟢 DEVENGADO")
                        if m_pdev > 0.005 or col_gasto_est != "DEVENGADO" or m_dev <= 0.005:
                            alerta_og_list.append(f"🚨 Descuadre: revisar GASTO vs Por Devengar (S/ {m_pdev:,.2f})")
                        elif not tiene_exp_dev:
                            if auto_asignado:
                                alerta_og_list.append("✅ OK en GASTO")
                            elif excede_tres:
                                alerta_og_list.append(f"⚠️ Evaluar ({len(lista_sugs)} opciones ORH): {excede_tres}")
                            else:
                                txt_dev_act = dev_r if dev_r else "vacío"
                                alerta_og_list.append(f"⚠️ Falta Exp. Devengado en GASTO (actual: {txt_dev_act})")
                        else:
                            alerta_og_list.append("✅ OK en GASTO")

                    elif tiene_exp_dev or auto_asignado:
                        est_og_list.append("🟡 SOLICITADO")
                        if re.search(r"\bUT\b|TESORER", u_txt.upper()):
                            alerta_og_list.append(f"⚠️ Alerta UT: Ya en UT, actualizar Monto.Dev. en GASTO (S/ {m_pdev:,.2f})")
                        else:
                            alerta_og_list.append(f"🔍 Hacer seguimiento: Tiene expediente por devengar (S/ {m_pdev:,.2f})")
                    elif excede_tres:
                        est_og_list.append("🟡 SOLICITADO")
                        alerta_og_list.append(f"⚠️ Evaluar ({len(lista_sugs)} opciones ORH): {excede_tres}")
                    elif tiene_exp_ini:
                        est_og_list.append("🟡 SOLICITADO")
                        alerta_og_list.append("⏳ En curso (sin Exp. Devengado)")
                    else:
                        est_og_list.append("⚪ PROGRAMADO")
                        alerta_og_list.append("📅 Programado (sin expediente)")


                df_og["Exp.Devengado"] = exp_dev_og_list
                df_og["Estado"] = est_og_list
                df_og["Situación / Ajuste"] = alerta_og_list
                df_og["SIGED.Ubicación"] = ubic_og_list
                df_og["Importe S/"] = df_og["Importe.Devengue"]
                df_pg_og = _filtrar_por_imputar_por_rubro(nom_gen)
                if not df_pg_og.empty:
                    filas_nog = []
                    for _, rp in df_pg_og.iterrows():
                        cod_p = str(rp.get("Número de registro", "")).strip().upper()
                        asunto_p = str(rp.get("Asunto", "")).strip()
                        adm_p = str(rp.get("Administrado", "")).strip()
                        area_p = str(rp.get("Área", "DRE")).strip().upper()
                        ubic_p = f"{rp.get('Ubicación Área', '')} ({rp.get('Ubicación Persona', '')})".strip(" ()") or area_p
                        dt_p = rp.get("Fecha_Creacion_DT", pd.NaT)
                        fec_p = dt_p.strftime("%d/%m/%Y") if pd.notna(dt_p) else str(rp.get("Fecha de creación", "")).strip()
                        mes_p = dt_p.strftime("%m/%Y") if pd.notna(dt_p) else "Sin mes"
                        m_siaf_p = re.search(r"siaf[^\d]{0,8}0*(\d{2,6})", asunto_p, re.IGNORECASE)
                        filas_nog.append({
                            "Programa": "", "Fuente": "",
                            "Estado": "⚠️ POR IMPUTAR",
                            "Situación / Ajuste": f"⚠️ Nuevo en SIGED (Por imputar en GASTO): registrar {cod_p}",
                            "Actividad": asunto_p,
                            "Dirección": area_p if area_p in ("SDEM", "SRT", "DRE", "UA") else "DRE",
                            "Persona": adm_p if adm_p not in ("", "0", "nan", "None", "-") else "",
                            "SIGA": "", "CCP": "", "SIAF": m_siaf_p.group(1) if m_siaf_p else "", "OS": "",
                            "Exp_Tramite_Ini": "", "Exp.Devengado": cod_p,
                            "Fecha.Devengue": fec_p, "Mes.Devengue": mes_p,
                            "_DT_Dev": dt_p, "SIGED.Ubicación": ubic_p, "Importe S/": 0.0
                        })
                    df_og = pd.concat([pd.DataFrame(filas_nog), df_og], ignore_index=True)


    
                og1, og2, og3, og4, og5 = st.columns([0.95, 0.85, 1.05, 1.2, 1.2])
                with og1:
                    sel_mesdev_og = st.selectbox("Mes Devengue", ["Todos"] + sorted([x for x in df_og["Mes.Devengue"].unique() if x and x != "Sin mes"], reverse=True), key=f"og_mesdev_{idx_g}")
                with og2:
                    sel_dir_og = st.selectbox("Dirección", ["Todas"] + sorted([x for x in df_og["Dirección"].unique() if x]), key=f"og_dir_{idx_g}")
                with og3:
                    sel_est_og = st.selectbox("Estado", ["Todos", "⚪ PROGRAMADO", "🟡 SOLICITADO", "🟢 DEVENGADO"], key=f"og_est_{idx_g}")
                with og4:
                    sel_sit_og = st.selectbox("Situación / Ajuste", [
                        "Todos",
                        "🚨 Descuadres de devengue",
                        "⚠️ Alertas UT / Pendientes",
                        "🔍 Hacer seguimiento (Por devengar)"
                    ], key=f"og_sit_{idx_g}")
                with og5:
                    sel_per_og = st.selectbox("Persona / Proveedor", ["Todas"] + sorted([x for x in df_og["Persona"].unique() if x]), key=f"og_per_{idx_g}")
    
                ogb_txt, ogb_limp = st.columns([5.2, 0.85])
                with ogb_txt:
                    txt_busq_og = st.text_input(
                        f"Buscar en {nom_gen}",
                        placeholder=f"🔎 Buscar en {nom_gen}: SIAF, SIGA, OS, expediente, proveedor o actividad...",
                        key=f"og_txt_{idx_g}",
                        label_visibility="collapsed"
                    )
                with ogb_limp:
                    if st.button("🧹 Limpiar", key=f"btn_limp_og_{idx_g}", use_container_width=True):
                        for k in [f"og_mesdev_{idx_g}", f"og_dir_{idx_g}", f"og_est_{idx_g}", f"og_sit_{idx_g}", f"og_per_{idx_g}", f"og_txt_{idx_g}"]:
                            st.session_state.pop(k, None)
                        st.rerun()
    
                if sel_mesdev_og != "Todos":
                    df_og = df_og[df_og["Mes.Devengue"] == sel_mesdev_og]
                if sel_dir_og != "Todas":
                    df_og = df_og[df_og["Dirección"] == sel_dir_og]
                if sel_est_og != "Todos":
                    df_og = df_og[df_og["Estado"] == sel_est_og]
                if sel_sit_og == "🚨 Descuadres de devengue":
                    df_og = df_og[df_og["Situación / Ajuste"].str.startswith("🚨")]
                elif sel_sit_og == "⚠️ Alertas UT / Pendientes":
                    df_og = df_og[df_og["Situación / Ajuste"].str.startswith("⚠️")]
                elif sel_sit_og == "🔍 Hacer seguimiento (Por devengar)":
                    df_og = df_og[df_og["Situación / Ajuste"].str.startswith("🔍")]
                if sel_per_og != "Todas":
                    df_og = df_og[df_og["Persona"] == sel_per_og]
                if txt_busq_og and txt_busq_og.strip():
                    t_og = txt_busq_og.strip().lower()
                    blob_og = df_og.fillna("").astype(str).agg(" ".join, axis=1).str.lower()
                    df_og = df_og[blob_og.str.contains(re.escape(t_og), na=False)]
    
    
                df_og = ordenar_tabla_operativa(df_og, "Estado", "_DT_Dev")
    
    
                if df_og.empty:
                    st.info(f"Sin registros en {nom_gen} para los filtros elegidos.")
                else:
                    def _limp_celda_og(val):
                        return re.sub(
                            r"(?<=[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9])\.(?=[A-Za-zÁÉÍÓÚÜÑáéíóúüñ])",
                            " ",
                            str(val or "").replace("No.Aplica", "No Aplica")
                        ).strip()

                    def _fmt_siged_og(r):
                        dev_html = str(r.get("Exp.Devengado", "") or "").strip()
                        dev_plano = _limp_celda_og(re.sub(r"<[^>]+>", " ", dev_html).split("(Ref.:")[0]).strip()
                        ini_v = _limp_celda_og(r.get("Exp_Tramite_Ini", ""))
                        if ini_v.lower() in ("nan", "none", "no aplica", "-"):
                            ini_v = ""
                        sit_v = str(r.get("Situación / Ajuste", ""))
                        estilo_sub = "color:#0C4A6E;" if sit_v.startswith("🔍") else "opacity:0.68;"
                        if dev_plano and ini_v and ini_v != dev_plano:
                            return (
                                f"{dev_html}<br>"
                                f"<span style='font-style:italic; font-size:0.72rem; {estilo_sub}'>"
                                f"(Inicio: {ini_v})</span>"
                            )
                        if dev_plano and ini_v == dev_plano:
                            return (
                                f"{dev_html}<br>"
                                f"<span style='font-style:italic; font-size:0.72rem; color:#B45309;'>"
                                f"(Inicio: mismo expediente)</span>"
                            )
                        if dev_plano and not ini_v:
                            return (
                                f"{dev_html}<br>"
                                f"<span style='font-style:italic; font-size:0.72rem; color:#B45309;'>"
                                f"(Inicio: sin registrar)</span>"
                            )
                        return ini_v or dev_html

                    df_og_tab = df_og.copy()
                    df_og_tab["SIGED"] = df_og_tab.apply(_fmt_siged_og, axis=1)

                    cols_og_show = [
                        "Programa", "Fuente", "Estado", "Situación / Ajuste", "Actividad",
                        "Dirección", "Persona", "SIGA", "CCP", "SIAF", "OS",
                        "SIGED", "Fecha.Devengue",
                        "SIGED.Ubicación", "Importe S/"
                    ]
                    df_og_tab = df_og_tab[cols_og_show].copy()
                    tot_og = {c: "" for c in df_og_tab.columns}
                    tot_og["Programa"] = "TOTAL GENERAL"
                    tot_og["Importe S/"] = df_og_tab["Importe S/"].sum()
                    df_og_tab = pd.concat([df_og_tab, pd.DataFrame([tot_og])], ignore_index=True)

                    def estilo_og(row):
                        if str(row["Programa"]) == "TOTAL GENERAL":
                            return ["background-color: #DBEAFE; color: #1E3A8A; font-weight: 800; border-top: 2px solid #93C5FD;"] * len(row)
                        if str(row["Situación / Ajuste"]).startswith("🚨"):
                            return ["background-color: #FEE2E2; color: #991B1B;"] * len(row)
                        if str(row["Situación / Ajuste"]).startswith("⚠️"):
                            return ["background-color: #FEF3C7;"] * len(row)
                        if str(row["Situación / Ajuste"]).startswith("🔍"):
                            return ["background-color: #E0F2FE; color: #0369A1;"] * len(row)
                        return [""] * len(row)

                    df_og_tab = limpiar_puntos_texto(df_og_tab, ["Actividad", "SIGA", "SIAF", "CCP", "OS"])
                    df_og_tab = formatear_cabeceras_ejecutivas(df_og_tab)
                    styler_og = (
                        df_og_tab.style
                        .format({"Importe S/": "{:,.2f}"})
                        .apply(estilo_og, axis=1)
                        .set_table_styles([
                            {"selector": "table", "props": [("width", "100%"), ("border-collapse", "separate"), ("border-spacing", "0"), ("font-size", "0.80rem")]},
                            {"selector": "th", "props": [("background-color", "#EFF6FF"), ("color", "#1E293B"), ("font-weight", "700"), ("padding", "8px 9px"), ("border-bottom", "2px solid rgba(59, 130, 246, 0.35)"), ("white-space", "nowrap"), ("text-align", "left !important")]},
                            {"selector": "th:last-child, td:last-child", "props": [("text-align", "right !important"), ("font-weight", "700")]},
                            {"selector": "td", "props": [("padding", "6px 9px"), ("border-bottom", "1px solid rgba(128,128,128,0.12)"), ("white-space", "nowrap")]},
                            {"selector": "td:nth-child(4), td:nth-child(5), td:nth-child(7), td:nth-child(14)", "props": [("white-space", "normal !important"), ("min-width", "145px"), ("max-width", "235px")]},
                            {"selector": "td:nth-child(12)", "props": [("white-space", "nowrap !important"), ("line-height", "1.35")]}
                        ])
                    )

                    st.caption(f"Mostrando **{len(df_og):,}** registros detallados en **{nom_gen}**")
                    st.markdown(f"<div style='overflow-x: auto; border-radius: 12px; border: 1px solid rgba(128,128,128,0.18);'>{styler_og.hide(axis='index').to_html()}</div>", unsafe_allow_html=True)

  
    _render_subtabs_siged()

    
    @st.cache_data(ttl=1800)
    def generar_excel_siged_bytes(_df_pg, _df_imp, _df_ot, _df_sig, _df_gas):
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine='openpyxl') as writer:
            _df_pg.drop(columns=["Fecha_Creacion_DT"], errors="ignore").to_excel(writer, index=False, sheet_name='Por_Imputar_GASTO')
            if not _df_imp.empty:
                _df_imp.drop(columns=["Fecha_Creacion_DT"], errors="ignore").to_excel(writer, index=False, sheet_name='Imputados_Trazabilidad')
            _df_ot.drop(columns=["Fecha_Creacion_DT"], errors="ignore").to_excel(writer, index=False, sheet_name='Otros_SIGED')
            _df_sig.to_excel(writer, index=False, sheet_name='SIGED_Completo')
            if not _df_gas.empty:
                _df_gas.to_excel(writer, index=False, sheet_name='GASTO')
        return buf.getvalue()

    if st.button("📦 Preparar Excel SIGED & Cruce (.xlsx)", use_container_width=True, key="btn_prep_excel_siged"):
        with st.spinner("Generando archivo Excel..."):
            st.session_state["_excel_siged_ready"] = generar_excel_siged_bytes(
                df_pend_gasto, df_imputados, df_otros_siged, df_siged, df_gasto
            )

    if st.session_state.get("_excel_siged_ready"):
        st.download_button(
            label="📥 Descargar Reporte SIGED & Cruce (.xlsx)",
            data=st.session_state["_excel_siged_ready"],
            file_name=f"SUNASS_SIGED_Cruce_{datetime.now().strftime('%Y-%m-%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
            on_click=lambda: registrar_evento_forense("Descargó Excel SIGED")
        )

