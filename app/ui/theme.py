"""Tema visual: la app como ventana de macOS, con la paleta y la tipografía de Gemini.

Solo presentación. Los colores base y la fuente viven en .streamlit/config.toml; aquí va la ventana,
la barra lateral, los controles y el acento de Gemini en lo que hace la IA.
"""
import html

import streamlit as st

# Pasos del flujo tal como los recorre main.py; "error" se muestra sobre el paso de análisis.
_STEPS = [
    ("Inicio", "home"),
    ("Establecimiento", "building"),
    ("Video o fotos", "camera"),
    ("Análisis", "sparkles"),
    ("Resultados", "table"),
]
_STEP_INDEX = {"home": 0, "establecimiento": 1, "multimedia": 2, "procesando": 3, "error": 3, "resultados": 4}
_WINDOW_TITLE = {
    "home": "IPERC al Toque",
    "establecimiento": "Datos del establecimiento",
    "multimedia": "Video o fotografías",
    "procesando": "Analizando…",
    "error": "Análisis interrumpido",
    "resultados": "Resultados",
}

_ICON_PATHS = {
    "home": '<path d="M3 8.2 10 3l7 5.2V16a1 1 0 0 1-1 1h-3.5v-4.5h-5V17H4a1 1 0 0 1-1-1Z"/>',
    "building": '<path d="M3.5 17V5.5L10 3l6.5 2.5V17M2 17h16M7 8h1.5M11.5 8H13M7 11h1.5M11.5 11H13M8.5 17v-3h3v3"/>',
    "camera": '<rect x="2.5" y="5.5" width="10.5" height="9" rx="2"/><path d="m13 9 4.5-2.5v7L13 11"/>',
    "sparkles": '<path d="M8 3.5c.5 3 1.5 4 4.5 4.5-3 .5-4 1.5-4.5 4.5-.5-3-1.5-4-4.5-4.5 3-.5 4-1.5 4.5-4.5Z"/>'
                '<path d="M14.5 11.5c.3 1.6.9 2.2 2.5 2.5-1.6.3-2.2.9-2.5 2.5-.3-1.6-.9-2.2-2.5-2.5 1.6-.3 2.2-.9 2.5-2.5Z"/>',
    "table": '<rect x="2.5" y="3.5" width="15" height="13" rx="2"/><path d="M2.5 8h15M2.5 12.2h15M7.5 8v8.5"/>',
    "check": '<path d="m5 10.5 3.2 3L15 6.5"/>',
}


def icon(name: str, size: int = 16) -> str:
    return (
        f'<svg class="mac-icon" width="{size}" height="{size}" viewBox="0 0 20 20" fill="none" '
        f'stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" '
        f'aria-hidden="true">{_ICON_PATHS[name]}</svg>'
    )


_APP_ICON = (
    '<svg class="mac-appicon" width="30" height="30" viewBox="0 0 32 32" aria-hidden="true">'
    '<defs><linearGradient id="gm" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#4796E3"/><stop offset=".55" stop-color="#9177C7"/>'
    '<stop offset="1" stop-color="#CA6673"/></linearGradient></defs>'
    '<rect width="32" height="32" rx="7.5" fill="url(#gm)"/>'
    '<path d="M16 6.5 24 9.6v6.1c0 4.9-3.4 8.6-8 9.8-4.6-1.2-8-4.9-8-9.8V9.6Z" fill="#fff" fill-opacity=".95"/>'
    '<path d="m12.3 16.1 2.6 2.5 4.9-5.1" fill="none" stroke="#5B6FD0" stroke-width="2.1" '
    'stroke-linecap="round" stroke-linejoin="round"/></svg>'
)

_CSS = """
<style>
:root {
  --g-blue: #4796E3; --g-violet: #9177C7; --g-rose: #CA6673;
  --g-gradient: linear-gradient(100deg, #4796E3 0%, #9177C7 52%, #CA6673 100%);
  --ink: #1F1F1F; --ink-2: #444746; --ink-3: #5E6266;
  --accent: #0B57D0; --accent-hover: #0842A0; --accent-soft: #D3E3FD; --accent-ink: #041E49;
  --surface: #FFFFFF; --surface-2: #F8FAFD; --surface-3: #F0F4F9;
  --hairline: rgba(0, 0, 0, .10); --hairline-strong: rgba(0, 0, 0, .16);
  --ring: 0 0 0 3.5px rgba(11, 87, 208, .32);
  --ease-out: cubic-bezier(.16, 1, .3, 1);
  --window-inset: 18px;
}

/* ---------- Escritorio y ventana ---------- */
html, body, .stApp {
  background:
    radial-gradient(60% 55% at 12% 18%, rgba(71, 150, 227, .55), transparent 70%),
    radial-gradient(50% 50% at 88% 12%, rgba(145, 119, 199, .48), transparent 70%),
    radial-gradient(55% 60% at 82% 92%, rgba(202, 102, 115, .38), transparent 70%),
    radial-gradient(45% 50% at 6% 96%, rgba(71, 150, 227, .30), transparent 70%),
    #E4E9F2 !important;
}
.stApp { font-feature-settings: "tnum" 0; }
::selection { background: var(--accent-soft); color: var(--accent-ink); }
* { caret-color: var(--accent); }

[data-testid="stAppViewContainer"] {
  inset: var(--window-inset) !important;
  border-radius: 12px;
  overflow: hidden;
  background: transparent;
  box-shadow:
    0 0 0 .5px rgba(0, 0, 0, .22),
    0 2px 6px rgba(20, 24, 40, .10),
    0 22px 60px -12px rgba(30, 30, 70, .38);
}
[data-testid="stMain"] {
  height: 100% !important; max-height: 100%;
  background: var(--surface);
  scrollbar-width: thin;
  scrollbar-color: rgba(0, 0, 0, .22) transparent;
}

/* ---------- Barra de título unificada ---------- */
[data-testid="stHeader"] {
  height: 52px !important; min-height: 0 !important; box-sizing: border-box; overflow: hidden;
  background: rgba(255, 255, 255, .78) !important;
  -webkit-backdrop-filter: saturate(180%) blur(20px);
  backdrop-filter: saturate(180%) blur(20px);
  border-bottom: .5px solid var(--hairline-strong);
  z-index: 990;
}
[data-testid="stHeader"]::before {
  content: var(--mac-window-title, "IPERC al Toque");
  position: absolute; left: 0; right: 0; top: 0; height: 52px;
  display: flex; align-items: center; justify-content: center;
  font: 600 13.5px/1 "Google Sans Flex", -apple-system, sans-serif;
  letter-spacing: .005em; color: var(--ink);
  pointer-events: none;
}
[data-testid="stToolbar"] { height: 52px; }
[data-testid="stAppDeployButton"], [data-testid="stStatusWidget"] { display: none !important; }
[data-testid="stMainMenu"] button, [data-testid="stExpandSidebarButton"] button,
[data-testid="stSidebarCollapseButton"] button {
  color: var(--ink-3); border-radius: 6px;
}
[data-testid="stMainMenu"] button:hover, [data-testid="stExpandSidebarButton"] button:hover,
[data-testid="stSidebarCollapseButton"] button:hover { background: rgba(0, 0, 0, .06); color: var(--ink); }

/* Semáforos de la ventana: en la barra lateral, o en la barra de título si la lateral está cerrada. */
[data-testid="stSidebarHeader"] { position: relative; height: 52px; padding-top: 0; align-items: center; }
[data-testid="stSidebarHeader"]::before,
.stApp:has([data-testid="stSidebar"][aria-expanded="false"]) [data-testid="stHeader"]::after {
  content: "";
  position: absolute; left: 18px; top: 20px;
  width: 52px; height: 12px;
  background:
    radial-gradient(circle at 6px 6px, #FF5F57 5.6px, rgba(0,0,0,.12) 6px, transparent 6.4px),
    radial-gradient(circle at 26px 6px, #FEBC2E 5.6px, rgba(0,0,0,.12) 6px, transparent 6.4px),
    radial-gradient(circle at 46px 6px, #28C840 5.6px, rgba(0,0,0,.12) 6px, transparent 6.4px);
  pointer-events: none;
}
.stApp:has([data-testid="stSidebar"][aria-expanded="false"]) [data-testid="stExpandSidebarButton"] {
  margin-left: 72px;
}

/* ---------- Barra lateral translúcida ---------- */
[data-testid="stSidebar"] {
  background: rgba(242, 244, 247, .86) !important;
  -webkit-backdrop-filter: saturate(180%) blur(28px);
  backdrop-filter: saturate(180%) blur(28px);
  border-right: .5px solid var(--hairline-strong);
  min-width: 232px !important; max-width: 280px !important;
}
[data-testid="stSidebarUserContent"] { padding: 4px 12px 20px; }
.mac-brand { display: flex; align-items: center; gap: 10px; padding: 4px 8px 18px; }
.mac-brand strong { display: block; font-size: 15px; font-weight: 600; color: var(--ink); line-height: 1.2; }
.mac-appicon { flex: none; filter: drop-shadow(0 1px 1.5px rgba(40, 30, 90, .25)); }
.mac-source-head {
  margin: 0 0 4px; padding: 0 10px;
  font-size: 11.5px; font-weight: 600; color: var(--ink-3);
}
.mac-source { list-style: none; margin: 0 0 18px; padding: 0; }
.mac-source li {
  display: flex; align-items: center; gap: 9px;
  height: 30px; padding: 0 10px; margin: 1px 0;
  border-radius: 7px;
  font-size: 14px; color: var(--ink);
}
.mac-source li .mac-icon { color: var(--accent); flex: none; }
.mac-source li.is-done { color: var(--ink-2); }
.mac-source li.is-done .mac-step-check { margin-left: auto; color: #188038; }
.mac-source li.is-current { background: var(--accent-soft); color: var(--accent-ink); font-weight: 500; }
.mac-source li.is-current .mac-icon { color: var(--accent-ink); }
.mac-source li.is-pending { color: var(--ink-3); }
.mac-source li.is-pending .mac-icon { color: var(--ink-3); }
.mac-sidenote { padding: 0 10px; font-size: 12.5px; line-height: 1.45; color: var(--ink-3); }
[data-testid="stSidebar"] [data-testid="stButton"] { padding: 0 2px; }

/* ---------- Contenido ---------- */
[data-testid="stMainBlockContainer"] {
  max-width: 1080px;
  padding: 84px 44px 56px !important;
}
h1, h2, h3, h4 { color: var(--ink); text-wrap: balance; }
[data-testid="stHeading"] h1 {
  font-size: 2rem; font-weight: 600; letter-spacing: -.02em; line-height: 1.15;
  padding: 0 0 .15rem;
}
[data-testid="stHeading"] h2 {
  font-size: 1.15rem; font-weight: 500; color: var(--ink-2); letter-spacing: 0; padding: 0 0 .6rem;
}
[data-testid="stHeading"] h3 { font-size: 1.1rem; font-weight: 600; }
[data-testid="stHeaderActionElements"] { display: none !important; }
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li { max-width: 72ch; }
[data-testid="stCaptionContainer"] { opacity: 1 !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: var(--ink-3) !important; }
[data-testid="stElementContainer"]:has(> [data-testid="stHeading"] h1) { margin-bottom: .35rem; }
hr { border-color: var(--hairline) !important; margin: 1.6rem 0 !important; }
[data-testid="stMetricValue"] { font-size: 1.6rem; font-variant-numeric: tabular-nums; font-weight: 600; }

/* Grupo con filas al estilo de Ajustes del Sistema */
.mac-group {
  margin: 1.4rem 0 1.6rem;
  background: var(--surface-2);
  border: .5px solid var(--hairline-strong);
  border-radius: 12px;
  overflow: hidden;
}
.mac-row { display: grid; grid-template-columns: 34px 1fr; gap: 0 14px; align-items: center; padding: 14px 18px; }
.mac-row + .mac-row { border-top: .5px solid var(--hairline); }
.mac-row-icon {
  grid-row: span 2;
  width: 34px; height: 34px; border-radius: 9px;
  display: grid; place-items: center;
  background: var(--surface); color: var(--accent);
  box-shadow: 0 0 0 .5px var(--hairline-strong), 0 1px 2px rgba(0, 0, 0, .06);
}
.mac-row strong { font-size: 15px; font-weight: 600; color: var(--ink); }
.mac-row span { font-size: 14px; color: var(--ink-2); }

/* ---------- Controles ---------- */
button[data-testid^="stBaseButton-secondary"], button[data-testid="stBaseButton-secondaryFormSubmit"] {
  background: var(--surface);
  border: .5px solid var(--hairline-strong);
  box-shadow: 0 1px 1.5px rgba(0, 0, 0, .07);
  color: var(--ink); font-weight: 500;
  min-height: 36px;
  transition: background-color .15s var(--ease-out), box-shadow .15s var(--ease-out);
}
button[data-testid^="stBaseButton-secondary"]:hover { background: #F4F6F9; border-color: var(--hairline-strong); color: var(--ink); }
button[data-testid^="stBaseButton-secondary"]:active { background: #E9ECF1; }
button[data-testid^="stBaseButton-primary"], button[data-testid="stBaseButton-primaryFormSubmit"] {
  background: linear-gradient(180deg, #1F67DC 0%, #0B57D0 100%);
  border: .5px solid rgba(4, 30, 73, .35);
  box-shadow: 0 1px 2px rgba(11, 87, 208, .35), inset 0 .5px 0 rgba(255, 255, 255, .25);
  color: #fff; font-weight: 500;
  min-height: 38px;
  transition: filter .15s var(--ease-out), box-shadow .2s var(--ease-out);
}
button[data-testid^="stBaseButton-primary"]:hover { background: linear-gradient(180deg, #145CD3 0%, var(--accent-hover) 100%); color: #fff; }
button[data-testid^="stBaseButton-primary"]:active { filter: brightness(.94); }
button:disabled, button[disabled] { opacity: .45; box-shadow: none !important; }
button:focus-visible, [role="tab"]:focus-visible, summary:focus-visible, a:focus-visible {
  outline: none !important; box-shadow: var(--ring) !important;
}

/* Botones con ancho propio, como en macOS */
[data-testid="stMain"] [data-testid="stButton"] button, [data-testid="stMain"] [data-testid="stDownloadButton"] button,
[data-testid="stMain"] [data-testid="stFormSubmitButton"] button {
  width: auto !important; min-width: 148px; padding: 0 22px;
}

[data-testid="stMain"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child:not(:first-child) [data-testid="stButton"] {
  display: flex; justify-content: flex-end;
}

/* Lo que hace la IA lleva el borde de Gemini */
.st-key-start_analysis button, .st-key-run_analysis button {
  border: 2px solid transparent !important;
  background:
    linear-gradient(180deg, #1F67DC, #0B57D0) padding-box,
    var(--g-gradient) border-box !important;
  box-shadow: 0 6px 18px -6px rgba(145, 119, 199, .65), 0 1px 2px rgba(11, 87, 208, .3) !important;
  min-height: 42px; font-size: 15.5px;
}
.st-key-start_analysis button:hover, .st-key-run_analysis button:hover {
  background:
    linear-gradient(180deg, #145CD3, var(--accent-hover)) padding-box,
    var(--g-gradient) border-box !important;
  box-shadow: 0 8px 24px -6px rgba(145, 119, 199, .8), 0 1px 2px rgba(11, 87, 208, .3) !important;
}
.st-key-start_analysis button:disabled, .st-key-run_analysis button:disabled {
  background: linear-gradient(#E8EAED, #E8EAED) padding-box, linear-gradient(#D3D7DD, #D3D7DD) border-box !important;
  color: var(--ink-3) !important; opacity: 1;
}

/* Campos */
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="textarea"], [data-baseweb="base-input"] {
  background: var(--surface) !important;
  border-radius: 7px !important;
  transition: box-shadow .15s var(--ease-out);
}
[data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:focus-within, [data-baseweb="textarea"]:focus-within {
  box-shadow: var(--ring); border-color: var(--accent) !important;
}
[data-testid="stWidgetLabel"] p { font-weight: 500; color: var(--ink); font-size: 14px; }

/* Formulario como hoja de ajustes */
[data-testid="stForm"] {
  background: var(--surface-2);
  border: .5px solid var(--hairline-strong) !important;
  border-radius: 12px;
  padding: 22px 24px 20px;
}

/* Zona de carga */
[data-testid="stFileUploaderDropzone"] {
  background: var(--surface-2);
  border: 1.5px dashed #B7BEC9;
  border-radius: 12px;
  padding: 28px;
  transition: border-color .2s var(--ease-out), background-color .2s var(--ease-out);
}
[data-testid="stFileUploaderDropzone"]:hover { border-color: var(--accent); background: #F2F6FD; }

/* Pestañas como control segmentado */
[data-testid="stTabs"] [role="tablist"] {
  gap: 2px; padding: 3px; width: fit-content; max-width: 100%;
  background: #E9ECF1; border-radius: 9px; overflow-x: auto; border: 0; box-shadow: none;
}
[data-testid="stTabs"] [role="tablist"]::before, [data-testid="stTabs"] [role="tablist"]::after,
[data-testid="stTabs"] .react-aria-SelectionIndicator { display: none !important; }
[data-testid="stTabs"] [role="tab"] {
  height: 30px; padding: 0 14px; border-radius: 7px; white-space: nowrap; border: 0 !important;
  transition: background-color .2s var(--ease-out), box-shadow .2s var(--ease-out);
}
[data-testid="stTabs"] [role="tab"] p { font-size: 13.5px; font-weight: 500; color: var(--ink-2); }
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
  background: var(--surface);
  box-shadow: 0 1px 2px rgba(0, 0, 0, .14), 0 0 0 .5px rgba(0, 0, 0, .06);
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] p { color: var(--ink); }
[data-testid="stTabs"] [data-testid="stTabPanel"] { padding-top: 1.2rem; }

/* Grupos desplegables */
[data-testid="stExpander"] details {
  border: .5px solid var(--hairline-strong) !important;
  border-radius: 10px !important;
  background: var(--surface);
}
[data-testid="stExpander"] summary { font-weight: 500; }
[data-testid="stExpander"] summary:hover { color: var(--accent); }

/* Estado del análisis: el borde de Gemini gira mientras la IA trabaja */
@property --mac-angle { syntax: "<angle>"; initial-value: 0deg; inherits: false; }
[data-testid="stExpander"]:has([data-testid="stExpanderIconSpinner"]) details {
  border: 1.5px solid transparent !important;
  background:
    linear-gradient(var(--surface), var(--surface)) padding-box,
    conic-gradient(from var(--mac-angle), #4796E3, #9177C7, #CA6673, #9177C7, #4796E3) border-box;
  box-shadow: 0 10px 30px -14px rgba(145, 119, 199, .7);
  animation: mac-orbit 2.6s linear infinite;
}
@keyframes mac-orbit { to { --mac-angle: 360deg; } }

/* Avisos */
[data-testid="stAlertContainer"] { border-radius: 10px; border: .5px solid transparent; }
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) [data-testid="stAlertContainer"] {
  background: #FEF7E0; border-color: #F5DFA0; color: #5C3D00;
}
[data-testid="stAlertContentWarning"] p, [data-testid="stAlertContentWarning"] { color: #5C3D00 !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) [data-testid="stAlertContainer"] {
  background: #EEF3FD; border-color: #D3E3FD;
}
[data-testid="stAlertContentInfo"] p, [data-testid="stAlertContentInfo"] { color: #0842A0 !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) [data-testid="stAlertContainer"] {
  background: #E6F4EA; border-color: #C4E7CF;
}
[data-testid="stAlertContentSuccess"] p, [data-testid="stAlertContentSuccess"] { color: #0D652D !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) [data-testid="stAlertContainer"] {
  background: #FCE8E6; border-color: #F6C9C4;
}
[data-testid="stAlertContentError"] p, [data-testid="stAlertContentError"] { color: #A50E0E !important; }

/* Tablas y barras de confianza */
[data-testid="stDataFrame"] {
  border-radius: 10px; overflow: hidden;
  box-shadow: 0 0 0 .5px var(--hairline-strong);
}
[data-testid="stProgressBarTrack"] { background: #E3E7ED !important; border-radius: 99px; height: 6px; }
[data-testid="stProgressBarTrack"] > div { background: var(--g-gradient) !important; border-radius: 99px; }

/* Nivel de riesgo */
.mac-hazard { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin: .2rem 0 .1rem; }
.mac-hazard h4 { margin: 0; padding: 0; font-size: 1.15rem; font-weight: 600; color: var(--ink); }
.mac-level {
  display: inline-flex; align-items: center; gap: 6px;
  height: 24px; padding: 0 10px; border-radius: 99px;
  font-size: 12.5px; font-weight: 600; white-space: nowrap;
}
.mac-level::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: currentColor; }
.mac-level--low { background: #E6F4EA; color: #0D652D; }
.mac-level--mid { background: #FEF7E0; color: #7A4E00; }
.mac-level--high { background: #FEEFE3; color: #A4400B; }
.mac-level--critical { background: #FCE8E6; color: #A50E0E; }
.mac-level--pending { background: #EEF0F3; color: var(--ink-2); }

/* Marcas de peligro: número con el color del círculo dibujado en la imagen */
.mac-marker {
  display: inline-grid; place-items: center; flex: none;
  width: 24px; height: 24px; border-radius: 50%;
  font-size: 12.5px; font-weight: 700; font-variant-numeric: tabular-nums;
  box-shadow: 0 0 0 2px #fff, 0 1px 3px rgba(0, 0, 0, .25);
}
.mac-legend { display: flex; flex-direction: column; gap: 8px; margin: .2rem 0 1rem; }
.mac-legend > span { display: flex; align-items: center; gap: 10px; font-size: 14px; color: var(--ink-2); }
[data-testid="stImage"] img { border-radius: 10px; box-shadow: 0 0 0 .5px var(--hairline-strong); }

/* ---------- Ventanas angostas: la ventana ocupa todo ---------- */
@media (max-width: 760px) {
  :root { --window-inset: 0px; }
  [data-testid="stAppViewContainer"] { border-radius: 0; box-shadow: none; }
  [data-testid="stMainBlockContainer"] { padding: 76px 18px 40px !important; }
  [data-testid="stHeading"] h1 { font-size: 1.6rem; }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition-duration: 0s !important; animation: none !important; }
}
</style>
"""

LEVEL_CLASS = {
    "Trivial": "low", "Tolerable": "low", "Moderado": "mid", "Importante": "high", "Intolerable": "critical",
}


def level_chip(level: str | None) -> str:
    variant = LEVEL_CLASS.get(level or "", "pending")
    return f'<span class="mac-level mac-level--{variant}">{html.escape(level or "Pendiente de validación")}</span>'


def marker_badge(number: int, color: tuple[int, int, int]) -> str:
    """Número del peligro con el mismo color que su círculo en la imagen."""
    r, g, b = color
    ink = "#202124" if (r * 299 + g * 587 + b * 114) / 1000 > 150 else "#fff"
    return f'<span class="mac-marker" style="background:rgb({r},{g},{b});color:{ink}">{number}</span>'


def apply(step: str) -> None:
    """Inyecta el tema y el título de la ventana para el paso actual."""
    title = _WINDOW_TITLE.get(step, "IPERC al Toque").replace('"', "")
    st.markdown(
        _CSS + f'<style>:root {{ --mac-window-title: "{title}"; }}</style>',
        unsafe_allow_html=True,
    )


def sidebar(step: str) -> None:
    """Marca de la app y lista de pasos (solo indicador; la navegación sigue siendo la del flujo)."""
    current = _STEP_INDEX.get(step, 0)
    rows = []
    for index, (label, icon_name) in enumerate(_STEPS):
        state = "is-done" if index < current else "is-current" if index == current else "is-pending"
        check = f'<span class="mac-step-check">{icon("check", 14)}</span>' if index < current else ""
        aria = ' aria-current="step"' if index == current else ""
        rows.append(f'<li class="{state}"{aria}>{icon(icon_name)}<span>{label}</span>{check}</li>')
    st.markdown(
        f'<div class="mac-brand">{_APP_ICON}<strong>IPERC al Toque</strong></div>'
        f'<p class="mac-source-head">Pasos</p><ol class="mac-source">{"".join(rows)}</ol>',
        unsafe_allow_html=True,
    )
