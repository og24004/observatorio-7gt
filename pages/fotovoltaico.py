# ============================================================
# PAGES/FOTOVOLTAICO.PY — Sección Fotovoltaica
# ============================================================

import math
import plotly.graph_objects as go
from dash import html, dcc, register_page, callback, Output, Input
import sys
sys.path.insert(0, ".")
from datos_dashboard import DF_FV, STATS_FV, INVERSORES_ACTIVOS

register_page(__name__, path="/fotovoltaico", name="Fotovoltaica")

NARANJA = "#E8762C"; AZUL = "#1B3A5C"; VERDE = "#3D7068"
DORADO  = "#D4A23A"; CARBON = "#2A2A28"; BLANCO = "#FFFFFF"

PALETA_ANIOS = {2023:"#EF6C00", 2024:"#FB8C00", 2025:"#FFB74D", 2026:"#FFD54F"}

LABELS_PYRA = {
    "IntSolIrr_PYRA0102": "Irradiancia Solar (W/m²)",
    "TmpAmb C_PYRA0102":  "Temperatura Ambiente (°C)",
    "TmpMdul C_PYRA0102": "Temperatura del Módulo (°C)",
}

PREFIJOS_INV = {
    "Pac":     "Potencia AC Activa (W)",
    "E-Total": "Energía Total Acumulada (kWh)",
    "Vpv":     "Voltaje DC del Panel (V)",
    "Ipv":     "Corriente DC del Panel (A)",
}

ANIOS_DISPONIBLES = [2023, 2024, 2025, 2026]


# ── Auxiliares ────────────────────────────────────────────────

def columnas_pyra_disponibles(anio):
    df = DF_FV.get(anio)
    if df is None or len(df) == 0: return []
    return [c for c in LABELS_PYRA if c in df.columns]

def inversores_con_prefijo(anio, prefijo):
    df = DF_FV.get(anio)
    if df is None or len(df) == 0: return []
    return [c for c in df.columns if c.startswith(prefijo + "_INV")]

def stats_variable(anio, variable):
    anio_str = str(anio)
    if anio_str not in STATS_FV: return {}
    return {m: d[variable] for m, d in STATS_FV[anio_str].items()
            if variable in d}

def _fig_vacia(msg="Sin datos"):
    fig = go.Figure()
    fig.add_annotation(text=msg, xref="paper", yref="paper",
                       x=0.5, y=0.5, showarrow=False,
                       font=dict(size=14, color=CARBON), opacity=0.5)
    fig.update_layout(height=280, paper_bgcolor=BLANCO,
                      plot_bgcolor=BLANCO, template="plotly_white",
                      margin=dict(t=10,b=10,l=10,r=10))
    return fig


# ── Gráficos ──────────────────────────────────────────────────

def fig_tendencia_fv(anio_1, anio_2, variable, label):
    fig = go.Figure()
    for anio in [a for a in [anio_1, anio_2] if a]:
        stats = stats_variable(anio, variable)
        meses = sorted([m for m in stats if m != "HISTORICO"])
        if not meses: continue
        medias = [stats[m]["media"] for m in meses]
        p25s   = [stats[m]["p25"]   for m in meses]
        p75s   = [stats[m]["p75"]   for m in meses]
        color  = PALETA_ANIOS.get(anio, NARANJA)
        r,g,b  = int(color[1:3],16), int(color[3:5],16), int(color[5:7],16)
        eje_x  = [m[5:] for m in meses] if (anio_2 and anio_2 != anio_1) else meses
        fig.add_trace(go.Scatter(
            x=meses+meses[::-1], y=p75s+p25s[::-1],
            fill="toself", fillcolor=f"rgba({r},{g},{b},0.10)",
            line=dict(color="rgba(0,0,0,0)"), showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(
            x=eje_x, y=medias, mode="lines+markers", name=str(anio),
            line=dict(color=color, width=2.5),
            marker=dict(size=7, color=BLANCO, line=dict(color=color, width=2))))
    fig.update_layout(template="plotly_white", height=320,
                      margin=dict(t=10,b=40,l=50,r=20),
                      xaxis=dict(tickangle=-35, tickfont=dict(size=11)),
                      yaxis=dict(title=label),
                      legend=dict(orientation="h", y=-0.28),
                      paper_bgcolor=BLANCO, plot_bgcolor=BLANCO)
    return fig

def fig_histograma_fv(anio, variable, label, color=NARANJA):
    df = DF_FV.get(anio)
    if df is None or variable not in df.columns:
        return _fig_vacia("Sin datos para este año")
    datos = [float(v) for v in df[variable].dropna()]
    n = len(datos)
    if n == 0: return _fig_vacia("Sin datos válidos")
    k = int(1 + 3.322 * math.log10(n)) + 1
    minv, maxv = min(datos), max(datos)
    if minv == maxv: return _fig_vacia("Todos los valores son iguales")
    ancho = (maxv - minv) / k
    bordes = [minv + i * ancho for i in range(k+1)]
    bordes[-1] = maxv + 1e-9
    frecuencias = [0] * k
    for v in datos:
        for i in range(k):
            if bordes[i] <= v < bordes[i+1]:
                frecuencias[i] += 1; break
    media = sum(datos) / n
    etiquetas = [f"[{bordes[i]:.1f},{bordes[i+1]:.1f})" for i in range(k)]
    r,g,b = int(color[1:3],16), int(color[3:5],16), int(color[5:7],16)
    fig = go.Figure()
    fig.add_trace(go.Bar(x=etiquetas, y=frecuencias,
                         marker=dict(color=f"rgba({r},{g},{b},0.82)",
                                     line=dict(color="#cccccc",width=0.5)),
                         name="Frecuencia"))
    pos_media = (media - minv) / ancho
    fig.add_vline(x=pos_media, line=dict(color="#E53935",width=2,dash="dash"),
                  annotation_text=f"Media={media:.1f}",
                  annotation_position="top right")
    fig.update_layout(template="plotly_white", height=300,
                      margin=dict(t=10,b=60,l=50,r=20),
                      xaxis=dict(tickangle=-45, tickfont=dict(size=9)),
                      yaxis=dict(title="Frecuencia absoluta"),
                      bargap=0, paper_bgcolor=BLANCO, plot_bgcolor=BLANCO)
    return fig

def fig_boxplot_fv(anio, variable, label, color=NARANJA):
    stats = stats_variable(anio, variable)
    meses = sorted([m for m in stats if m != "HISTORICO"])
    if not meses: return _fig_vacia("Sin datos mensuales")
    q1s,medians,q3s,means,infs,sups = [],[],[],[],[],[]
    for m in meses:
        s = stats[m]; iqr = s["p75"] - s["p25"]
        q1s.append(s["p25"]); medians.append(s["p50"])
        q3s.append(s["p75"]); means.append(s["media"])
        infs.append(max(s["minimo"], s["p25"] - 1.5*iqr))
        sups.append(min(s["maximo"], s["p75"] + 1.5*iqr))
    r,g,b = int(color[1:3],16), int(color[3:5],16), int(color[5:7],16)
    fig = go.Figure()
    fig.add_trace(go.Box(
        x=meses, q1=q1s, median=medians, q3=q3s, mean=means,
        lowerfence=infs, upperfence=sups, name=label,
        marker=dict(color=color, size=4),
        line=dict(color=color, width=1.5),
        fillcolor=f"rgba({r},{g},{b},0.2)", showlegend=False))
    fig.update_layout(template="plotly_white", height=320,
                      margin=dict(t=10,b=50,l=50,r=20),
                      xaxis=dict(tickangle=-35, tickfont=dict(size=10)),
                      yaxis=dict(title=label),
                      paper_bgcolor=BLANCO, plot_bgcolor=BLANCO)
    return fig

def fig_comparativo_anual(variable, label):
    fig = go.Figure()
    for anio in ANIOS_DISPONIBLES:
        stats = stats_variable(anio, variable)
        meses = sorted([m for m in stats if m != "HISTORICO"])
        if not meses: continue
        meses_mm = [m[5:] for m in meses]
        medias   = [stats[m]["media"] for m in meses]
        color    = PALETA_ANIOS.get(anio, NARANJA)
        fig.add_trace(go.Bar(x=meses_mm, y=medias,
                             name=str(anio),
                             marker=dict(color=color, opacity=0.88)))
    fig.update_layout(
        template="plotly_white", height=340,
        margin=dict(t=10,b=50,l=50,r=20), barmode="group",
        xaxis=dict(
            tickvals=["01","02","03","04","05","06",
                      "07","08","09","10","11","12"],
            ticktext=["Ene","Feb","Mar","Abr","May","Jun",
                      "Jul","Ago","Sep","Oct","Nov","Dic"],
            tickfont=dict(size=11)),
        yaxis=dict(title=label),
        legend=dict(title=dict(text="Año:"), orientation="h", y=-0.25),
        paper_bgcolor=BLANCO, plot_bgcolor=BLANCO)
    return fig


# ── UI helpers ────────────────────────────────────────────────

def separador_seccion(titulo, color=NARANJA):
    return html.H2(titulo, style={
        "fontFamily":"'Newsreader',serif","color":color,
        "borderBottom":f"2.5px solid {color}","paddingBottom":"10px",
        "marginTop":"52px","marginBottom":"6px","fontSize":"26px"})

def subtitulo(texto):
    return html.P(texto, style={"fontSize":"13px","color":CARBON,
                                "opacity":"0.65","marginBottom":"12px"})

def kpi_card(eyebrow, valor, color=CARBON):
    return html.Div(style={
        "flex":"1","border":f"1px solid {CARBON}","borderRadius":"4px",
        "padding":"16px 18px","backgroundColor":BLANCO},
        children=[
            html.P(eyebrow, style={"fontSize":"11px","fontWeight":"600",
                                   "textTransform":"uppercase",
                                   "letterSpacing":"0.06em",
                                   "opacity":"0.6","margin":"0 0 6px 0"}),
            html.P(f"{valor:.2f}" if isinstance(valor,float) else str(valor),
                   style={"fontFamily":"'IBM Plex Mono',monospace",
                          "fontSize":"26px","fontWeight":"600",
                          "color":color,"margin":"0"})])

def control_label(texto):
    return html.Label(texto, style={
        "fontSize":"11px","fontWeight":"600","textTransform":"uppercase",
        "letterSpacing":"0.06em","marginBottom":"6px","display":"block"})

def panel_controles(children):
    return html.Div(style={
        "display":"flex","gap":"20px","flexWrap":"wrap",
        "alignItems":"flex-end","backgroundColor":BLANCO,
        "border":f"1px solid {CARBON}","borderRadius":"4px",
        "padding":"18px 24px","marginBottom":"28px"},
        children=children)


# ── Layout ────────────────────────────────────────────────────

layout = html.Div(
    style={"maxWidth":"1100px","margin":"0 auto",
           "padding":"40px 24px 80px 24px"},
    children=[

        html.H1("Sección Fotovoltaica",
                style={"color":NARANJA,"marginBottom":"6px"}),
        html.P("Planta solar — 2023 a 2026  |  Piranómetro PYRA0102 + Inversores WR725UAE",
               style={"color":CARBON,"opacity":"0.65","marginBottom":"32px"}),

        # ══ SECCIÓN A — PIRANÓMETRO ══════════════════════════
        separador_seccion("A — Piranómetro (Condiciones Ambientales)"),

        html.Div(style={"backgroundColor":"#FFF8E1","border":"1px solid #D4A23A",
                        "borderRadius":"4px","padding":"12px 16px",
                        "marginBottom":"20px","fontSize":"13px"},
                 children=[html.Strong("⚠ Nota: "),
                            "El piranómetro no registró datos en 2026. "
                            "Selecciona 2023, 2024 o 2025 para esta sección."]),

        panel_controles([
            html.Div([control_label("Año principal"),
                      dcc.Dropdown(id="sel-anio-pyra-1",
                                   options=[{"label":str(a),"value":a}
                                            for a in [2023,2024,2025]],
                                   value=2025, clearable=False,
                                   style={"width":"140px"})]),
            html.Div([control_label("Comparar con año"),
                      dcc.Dropdown(id="sel-anio-pyra-2",
                                   options=[{"label":"— Sin comparar —","value":0}]
                                           +[{"label":str(a),"value":a}
                                             for a in [2023,2024,2025]],
                                   value=0, clearable=False,
                                   style={"width":"200px"})]),
            html.Div([control_label("Variable ambiental"),
                      dcc.Dropdown(id="sel-var-pyra",
                                   options=[{"label":v,"value":k}
                                            for k,v in LABELS_PYRA.items()],
                                   value="IntSolIrr_PYRA0102", clearable=False,
                                   style={"width":"280px"})]),
        ]),

        html.Div(id="kpis-pyra",
                 style={"display":"flex","gap":"16px","marginBottom":"28px"}),

        subtitulo("Tendencia mensual con banda IQR. "
                  "Superpone dos años para comparación directa."),
        dcc.Graph(id="graf-tendencia-pyra"),

        html.Div(style={"display":"grid","gridTemplateColumns":"1fr 1fr",
                        "gap":"24px","marginTop":"24px"},
                 children=[
                     html.Div([subtitulo("Histograma de frecuencias (Sturges). "
                                         "Incluye registros nocturnos (valor 0)."),
                               dcc.Graph(id="graf-hist-pyra")]),
                     html.Div([subtitulo("Boxplot mensual. "
                                         "Bigotes: criterio de Tukey (1.5 × IQR)."),
                               dcc.Graph(id="graf-box-pyra")]),
                 ]),

        # ══ SECCIÓN B — INVERSORES ═══════════════════════════
        separador_seccion("B — Inversores (Generación Eléctrica)", AZUL),

        panel_controles([
            html.Div([control_label("Año principal"),
                      dcc.Dropdown(id="sel-anio-inv-1",
                                   options=[{"label":str(a),"value":a}
                                            for a in ANIOS_DISPONIBLES],
                                   value=2025, clearable=False,
                                   style={"width":"140px"})]),
            html.Div([control_label("Comparar con año"),
                      dcc.Dropdown(id="sel-anio-inv-2",
                                   options=[{"label":"— Sin comparar —","value":0}]
                                           +[{"label":str(a),"value":a}
                                             for a in ANIOS_DISPONIBLES],
                                   value=2024, clearable=False,
                                   style={"width":"200px"})]),
            html.Div([control_label("Variable eléctrica"),
                      dcc.Dropdown(id="sel-prefijo-inv",
                                   options=[
                                       {"label":"Potencia AC (W)",   "value":"Pac"},
                                       {"label":"Energía Total (kWh)","value":"E-Total"},
                                       {"label":"Voltaje DC (V)",     "value":"Vpv"},
                                       {"label":"Corriente DC (A)",   "value":"Ipv"},
                                   ],
                                   value="Pac", clearable=False,
                                   style={"width":"240px"})]),
            html.Div([control_label("Inversor"),
                      dcc.Dropdown(id="sel-inversor", options=[],
                                   value=None, clearable=False,
                                   style={"width":"160px"})]),
        ]),

        html.Div(id="kpis-inv",
                 style={"display":"flex","gap":"16px","marginBottom":"28px"}),

        subtitulo("Tendencia mensual del inversor seleccionado. "
                  "Compara dos años para identificar variaciones de rendimiento."),
        dcc.Graph(id="graf-tendencia-inv"),

        html.Div(style={"display":"grid","gridTemplateColumns":"1fr 1fr",
                        "gap":"24px","marginTop":"24px"},
                 children=[
                     html.Div([subtitulo("Boxplot mensual del año principal."),
                               dcc.Graph(id="graf-box-inv")]),
                     html.Div([subtitulo("Comparativo anual agrupado por mes — "
                                         "todos los años, media mensual."),
                               dcc.Graph(id="graf-comp-anual")]),
                 ]),
    ]
)


# ── Callbacks ─────────────────────────────────────────────────

@callback(
    Output("sel-inversor","options"),
    Output("sel-inversor","value"),
    Input("sel-anio-inv-1","value"),
    Input("sel-prefijo-inv","value"),
)
def actualizar_opciones_inversor(anio, prefijo):
    cols = inversores_con_prefijo(anio, prefijo)
    if not cols:
        for a in ANIOS_DISPONIBLES:
            cols = inversores_con_prefijo(a, prefijo)
            if cols: break
    opciones = [{"label": f"INV{c.split('_INV')[-1]}", "value": c}
                for c in cols]
    return opciones, (cols[0] if cols else None)


@callback(
    Output("kpis-pyra","children"),
    Output("graf-tendencia-pyra","figure"),
    Output("graf-hist-pyra","figure"),
    Output("graf-box-pyra","figure"),
    Input("sel-anio-pyra-1","value"),
    Input("sel-anio-pyra-2","value"),
    Input("sel-var-pyra","value"),
)
def actualizar_pyra(anio_1, anio_2, variable):
    label = LABELS_PYRA.get(variable, variable)
    color = PALETA_ANIOS.get(anio_1, NARANJA)
    anio_comp = anio_2 if anio_2 and anio_2 != anio_1 else None

    stats_hist = {}
    anio_str = str(anio_1)
    if anio_str in STATS_FV and "HISTORICO" in STATS_FV[anio_str]:
        stats_hist = STATS_FV[anio_str]["HISTORICO"].get(variable, {})

    kpis = html.Div(
        style={"display":"flex","gap":"14px","width":"100%"},
        children=[
            kpi_card("Media histórica",  stats_hist.get("media",   float("nan")), color),
            kpi_card("Mínimo",           stats_hist.get("minimo",  float("nan")), VERDE),
            kpi_card("Máximo",           stats_hist.get("maximo",  float("nan")), NARANJA),
            kpi_card("Desv. estándar",   stats_hist.get("desv_std",float("nan")), DORADO),
        ]) if stats_hist else html.Div()

    return (kpis,
            fig_tendencia_fv(anio_1, anio_comp, variable, label),
            fig_histograma_fv(anio_1, variable, label, color),
            fig_boxplot_fv(anio_1, variable, label, color))


@callback(
    Output("kpis-inv","children"),
    Output("graf-tendencia-inv","figure"),
    Output("graf-box-inv","figure"),
    Output("graf-comp-anual","figure"),
    Input("sel-anio-inv-1","value"),
    Input("sel-anio-inv-2","value"),
    Input("sel-prefijo-inv","value"),
    Input("sel-inversor","value"),
)
def actualizar_inversores(anio_1, anio_2, prefijo, columna):
    if not columna:
        v = _fig_vacia("Selecciona un inversor")
        return html.Div(), v, v, v

    label = PREFIJOS_INV.get(prefijo, prefijo)
    color = PALETA_ANIOS.get(anio_1, AZUL)
    anio_comp = anio_2 if anio_2 and anio_2 != anio_1 else None

    stats_hist = {}
    anio_str = str(anio_1)
    if anio_str in STATS_FV and "HISTORICO" in STATS_FV[anio_str]:
        stats_hist = STATS_FV[anio_str]["HISTORICO"].get(columna, {})

    kpis = html.Div(
        style={"display":"flex","gap":"14px","width":"100%"},
        children=[
            kpi_card("Media histórica",    stats_hist.get("media",   float("nan")), color),
            kpi_card("Máximo registrado",  stats_hist.get("maximo",  float("nan")), NARANJA),
            kpi_card("Desv. estándar",     stats_hist.get("desv_std",float("nan")), DORADO),
            kpi_card("Registros (n)",      stats_hist.get("n", 0),                  CARBON),
        ]) if stats_hist else html.Div()

    return (kpis,
            fig_tendencia_fv(anio_1, anio_comp, columna, label),
            fig_boxplot_fv(anio_1, columna, label, color),
            fig_comparativo_anual(columna, label))