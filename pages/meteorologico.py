# ============================================================
# PAGES/METEOROLOGICO.PY — Sección Meteorológica
# ------------------------------------------------------------
# Página completa con:
#   1. Selector de estación (UES/EEP) + selector de variable
#   2. Fila de KPIs (media, mín, máx, desv.std del histórico)
#   3. Gráfico de tendencia mensual (línea)
#   4. Histograma de frecuencias con Sturges
#   5. Boxplot mensual comparativo
#   6. Rosa de los vientos polar
#   7. Dispersión Pearson inter-estacional (fija, no cambia con selector)
# ============================================================

import math
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from dash import html, dcc, register_page, callback, Output, Input
import sys
sys.path.insert(0, ".")
from datos_dashboard import (
    obtener_df_estacion,
    obtener_stats_estacion,
    obtener_periodos_meteo,
    variables_meteo_disponibles,
    VARIABLES_METEO_LABELS,
    DF_UES, DF_EEP, STATS_METEO,
)

register_page(__name__, path="/meteorologico", name="Meteorológica")

# ── Colores de tema ───────────────────────────────────────────
AZUL     = "#1B3A5C"
NARANJA  = "#E8762C"
VERDE    = "#3D7068"
DORADO   = "#D4A23A"
CREMA    = "#FAF6EE"
CARBON   = "#2A2A28"
BLANCO   = "#FFFFFF"
AZUL_S   = "#EAF0F5"

# ── 16 rumbos con ángulos azimutales ─────────────────────────
TABLA_RUMBOS = {
    "N":0,"NNE":22.5,"NE":45,"ENE":67.5,"E":90,"ESE":112.5,
    "SE":135,"SSE":157.5,"S":180,"SSW":202.5,"SW":225,
    "WSW":247.5,"W":270,"WNW":292.5,"NW":315,"NNW":337.5,
}
ORDEN_RUMBOS = list(TABLA_RUMBOS.keys())


# ════════════════════════════════════════════════════════════
# FUNCIONES DE GRÁFICOS (Plotly)
# ════════════════════════════════════════════════════════════

def fig_tendencia_mensual(stats_estacion, variable, label_var, color):
    """Línea de evolución de la media mensual con banda P25-P75."""
    meses  = [p for p in stats_estacion if p != "HISTORICO"
               and variable in stats_estacion[p]]
    meses.sort()
    medias = [stats_estacion[m][variable]["media"] for m in meses]
    p25s   = [stats_estacion[m][variable]["p25"]   for m in meses]
    p75s   = [stats_estacion[m][variable]["p75"]   for m in meses]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=meses + meses[::-1],
        y=p75s + p25s[::-1],
        fill="toself", fillcolor=f"rgba({int(color[1:3],16)},"
             f"{int(color[3:5],16)},{int(color[5:7],16)},0.12)",
        line=dict(color="rgba(0,0,0,0)"),
        showlegend=False, name="Rango IQR",
    ))
    fig.add_trace(go.Scatter(
        x=meses, y=medias, mode="lines+markers",
        line=dict(color=color, width=2.5),
        marker=dict(size=7, color=BLANCO, line=dict(color=color, width=2)),
        name=f"Media {label_var}",
    ))
    fig.update_layout(
        template="plotly_white", height=320,
        margin=dict(t=30, b=40, l=50, r=20),
        xaxis=dict(tickangle=-35, tickfont=dict(size=11)),
        yaxis=dict(title=dict(text=label_var, font=dict(size=12))),
        legend=dict(orientation="h", y=-0.25),
        paper_bgcolor=BLANCO, plot_bgcolor=BLANCO,
    )
    return fig


def fig_histograma(df_estacion, variable, label_var, color):
    """Histograma de frecuencias con Regla de Sturges."""
    datos = [float(v) for v in df_estacion[variable].dropna()]
    n = len(datos)
    if n == 0:
        return go.Figure()

    # Sturges
    k = int(1 + 3.322 * math.log10(n)) + 1
    minv, maxv = min(datos), max(datos)
    ancho = (maxv - minv) / k
    bordes = [minv + i * ancho for i in range(k + 1)]
    bordes[-1] = maxv + 1e-9

    frecuencias = [0] * k
    for v in datos:
        for i in range(k):
            if bordes[i] <= v < bordes[i + 1]:
                frecuencias[i] += 1
                break

    media = sum(datos) / n
    etiquetas = [f"[{bordes[i]:.1f}, {bordes[i+1]:.1f})" for i in range(k)]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=etiquetas, y=frecuencias,
        marker=dict(color=color, opacity=0.85,
                    line=dict(color="#cccccc", width=0.5)),
        name="Frecuencia",
    ))
    pos_media = (media - minv) / ancho
    fig.add_vline(
        x=pos_media, line=dict(color="#E53935", width=2, dash="dash"),
        annotation_text=f"Media={media:.1f}",
        annotation_position="top right",
    )
    fig.update_layout(
        template="plotly_white", height=320,
        margin=dict(t=30, b=60, l=50, r=20),
        xaxis=dict(tickangle=-45, tickfont=dict(size=9)),
        yaxis=dict(title="Frecuencia absoluta"),
        bargap=0,
        paper_bgcolor=BLANCO, plot_bgcolor=BLANCO,
    )
    return fig


def fig_boxplot_mensual(df_estacion, stats_estacion, variable, label_var, color):
    """
    Boxplot mensual usando estadísticos pre-calculados.
    Una sola traza con vectores paralelos de todos los meses —
    go.Box requiere este enfoque cuando se usan q1/median/q3
    pre-calculados en lugar de datos crudos.
    """
    meses = [p for p in stats_estacion if p != "HISTORICO"
              and variable in stats_estacion[p]]
    meses.sort()

    if not meses:
        return go.Figure()

    q1s, medians, q3s, means = [], [], [], []
    inf_fences, sup_fences = [], []

    for mes in meses:
        s = stats_estacion[mes][variable]
        iqr = s["p75"] - s["p25"]
        q1s.append(s["p25"])
        medians.append(s["p50"])
        q3s.append(s["p75"])
        means.append(s["media"])
        inf_fences.append(max(s["minimo"], s["p25"] - 1.5 * iqr))
        sup_fences.append(min(s["maximo"], s["p75"] + 1.5 * iqr))

    r, g, b = int(color[1:3],16), int(color[3:5],16), int(color[5:7],16)

    fig = go.Figure()
    fig.add_trace(go.Box(
        x=meses,
        q1=q1s, median=medians, q3=q3s, mean=means,
        lowerfence=inf_fences, upperfence=sup_fences,
        name=label_var,
        marker=dict(color=color, size=4),
        line=dict(color=color, width=1.5),
        fillcolor=f"rgba({r},{g},{b},0.2)",
        showlegend=False,
    ))

    fig.update_layout(
        template="plotly_white", height=360,
        margin=dict(t=30, b=50, l=50, r=20),
        xaxis=dict(tickangle=-35, tickfont=dict(size=10)),
        yaxis=dict(title=label_var),
        paper_bgcolor=BLANCO, plot_bgcolor=BLANCO,
    )
    return fig


def fig_rosa_vientos(df_estacion, color):
    """Rosa de vientos polar con los 16 rumbos."""
    frecuencias = {r: 0 for r in ORDEN_RUMBOS}
    total = 0
    for v in df_estacion["Prevailing Wind Dir"].dropna():
        r = str(v).strip().upper()
        if r in frecuencias:
            frecuencias[r] += 1
            total += 1

    if total == 0:
        return go.Figure()

    r_vals   = [frecuencias[r] for r in ORDEN_RUMBOS]
    theta_vals = [TABLA_RUMBOS[r] for r in ORDEN_RUMBOS]
    pct_vals = [v / total * 100 for v in r_vals]

    fig = go.Figure()
    fig.add_trace(go.Barpolar(
        r=r_vals,
        theta=theta_vals,
        width=[22.5] * 16,
        marker=dict(
            color=r_vals,
            colorscale=[[0, f"rgba({int(color[1:3],16)},"
                            f"{int(color[3:5],16)},{int(color[5:7],16)},0.15)"],
                        [1, color]],
            line=dict(color=BLANCO, width=0.8),
        ),
        customdata=[[ORDEN_RUMBOS[i], pct_vals[i]] for i in range(16)],
        hovertemplate="<b>%{customdata[0]}</b><br>"
                      "Frecuencia: %{r}<br>"
                      "Porcentaje: %{customdata[1]:.1f}%<extra></extra>",
        name="Frecuencia",
    ))
    fig.update_layout(
        polar=dict(
            angularaxis=dict(
                tickvals=list(TABLA_RUMBOS.values()),
                ticktext=ORDEN_RUMBOS,
                direction="clockwise",
                rotation=90,
                tickfont=dict(size=11),
            ),
            radialaxis=dict(tickfont=dict(size=9)),
        ),
        template="plotly_white",
        height=380,
        margin=dict(t=40, b=40, l=60, r=60),
        paper_bgcolor=BLANCO,
        showlegend=False,
    )
    return fig


def fig_dispersion_pearson(variable, label_var):
    """Scatter inter-estacional UES vs EEP con línea de tendencia."""
    if variable not in DF_UES.columns or variable not in DF_EEP.columns:
        return go.Figure()

    idx_comun = DF_UES.index.intersection(DF_EEP.index)
    if len(idx_comun) == 0:
        return go.Figure()

    x_vals = DF_UES.loc[idx_comun, variable].dropna().values
    y_vals = DF_EEP.loc[idx_comun, variable].dropna().values
    n_min  = min(len(x_vals), len(y_vals))
    x_vals = x_vals[:n_min]
    y_vals = y_vals[:n_min]

    if n_min < 2:
        return go.Figure()

    # Pearson manual
    mx = sum(x_vals) / n_min
    my = sum(y_vals) / n_min
    num = sum((x_vals[i]-mx)*(y_vals[i]-my) for i in range(n_min))
    den_x = sum((v-mx)**2 for v in x_vals) ** 0.5
    den_y = sum((v-my)**2 for v in y_vals) ** 0.5
    r = num / (den_x * den_y) if den_x * den_y > 0 else float("nan")

    # Línea de tendencia
    b = num / sum((v-mx)**2 for v in x_vals) if sum((v-mx)**2 for v in x_vals) > 0 else 0
    a = my - b * mx
    xmin, xmax = float(min(x_vals)), float(max(x_vals))
    tend_x = [xmin, xmax]
    tend_y = [a + b * xmin, a + b * xmax]

    fig = go.Figure()
    fig.add_trace(go.Scattergl(
        x=x_vals, y=y_vals, mode="markers",
        marker=dict(size=3, color=AZUL, opacity=0.08),
        name="Registros",
    ))
    fig.add_trace(go.Scatter(
        x=tend_x, y=tend_y, mode="lines",
        line=dict(color=NARANJA, width=2, dash="dash"),
        name=f"r = {r:.4f}",
    ))
    fig.update_layout(
        template="plotly_white", height=350,
        margin=dict(t=30, b=50, l=60, r=20),
        xaxis=dict(title=f"UES — {label_var}"),
        yaxis=dict(title=f"EEP — {label_var}"),
        legend=dict(orientation="h", y=-0.25),
        paper_bgcolor=BLANCO, plot_bgcolor=BLANCO,
        annotations=[dict(
            text=f"<b>r de Pearson = {r:.4f}</b>  |  n = {n_min:,}",
            xref="paper", yref="paper", x=0.5, y=1.04,
            showarrow=False, font=dict(size=13, color=CARBON),
        )],
    )
    return fig


def tarjeta_kpi(eyebrow, valor, unidad="", color=CARBON):
    return html.Div(
        className="panel-kpi",
        style={"flex": "1"},
        children=[
            html.P(eyebrow, className="panel-kpi-eyebrow"),
            html.P(
                [html.Span(f"{valor:.2f}", className="panel-kpi-valor",
                           style={"color": color}),
                 html.Span(f" {unidad}", style={"fontSize": "14px",
                                                "opacity": "0.6"})],
            ),
        ],
    )


def seccion_titulo(texto, color=AZUL):
    return html.H3(texto, style={
        "fontFamily": "'Newsreader', serif", "color": color,
        "borderBottom": f"2px solid {color}", "paddingBottom": "8px",
        "marginTop": "48px", "marginBottom": "18px",
    })


# ════════════════════════════════════════════════════════════
# LAYOUT
# ════════════════════════════════════════════════════════════

layout = html.Div(
    style={"maxWidth": "1100px", "margin": "0 auto",
           "padding": "40px 24px 80px 24px"},
    children=[

        html.H1("Sección Meteorológica",
                style={"color": AZUL, "marginBottom": "6px"}),
        html.P("Estaciones 7GT-UES y 7GT-EEP — Feb 2025 – Jun 2026",
               style={"color": CARBON, "opacity": "0.65",
                      "marginBottom": "32px"}),

        # ── Fila de controles ─────────────────────────────────
        html.Div(
            style={"display": "flex", "gap": "24px",
                   "alignItems": "flex-end", "marginBottom": "32px",
                   "backgroundColor": BLANCO, "border": f"1px solid {CARBON}",
                   "borderRadius": "4px", "padding": "20px 24px"},
            children=[
                html.Div([
                    html.Label("Estación", style={
                        "fontSize": "11px", "fontWeight": "600",
                        "textTransform": "uppercase", "letterSpacing": "0.06em",
                        "marginBottom": "6px", "display": "block",
                    }),
                    dcc.Dropdown(
                        id="sel-estacion",
                        options=[
                            {"label": "7GT-UES (San Salvador)", "value": "UES"},
                            {"label": "7GT-EEP (La Paz)", "value": "EEP"},
                        ],
                        value="UES", clearable=False,
                        style={"width": "260px",
                               "fontFamily": "'Inter', sans-serif"},
                    ),
                ]),
                html.Div([
                    html.Label("Variable de análisis", style={
                        "fontSize": "11px", "fontWeight": "600",
                        "textTransform": "uppercase", "letterSpacing": "0.06em",
                        "marginBottom": "6px", "display": "block",
                    }),
                    dcc.Dropdown(
                        id="sel-variable-meteo",
                        options=[
                            {"label": v, "value": k}
                            for k, v in VARIABLES_METEO_LABELS.items()
                        ],
                        value="Temp - °C", clearable=False,
                        style={"width": "340px",
                               "fontFamily": "'Inter', sans-serif"},
                    ),
                ]),
            ],
        ),

        # ── KPIs históricos ───────────────────────────────────
        seccion_titulo("Resumen histórico"),
        html.Div(id="fila-kpis",
                 style={"display": "flex", "gap": "16px"}),

        # ── Tendencia mensual ─────────────────────────────────
        seccion_titulo("Evolución de la media mensual"),
        html.P(
            "Línea de media mensual con banda de rango intercuartílico (P25–P75).",
            style={"fontSize": "13px", "color": CARBON, "opacity": "0.65",
                   "marginBottom": "12px"},
        ),
        dcc.Graph(id="grafico-tendencia"),

        # ── Histograma ────────────────────────────────────────
        seccion_titulo("Distribución de frecuencias"),
        html.P(
            "Bins calculados dinámicamente con la Regla de Sturges: "
            "k = 1 + 3.322 · log₁₀(n). Incluye toda la serie histórica.",
            style={"fontSize": "13px", "color": CARBON, "opacity": "0.65",
                   "marginBottom": "12px"},
        ),
        dcc.Graph(id="grafico-histograma"),

        # ── Boxplot ───────────────────────────────────────────
        seccion_titulo("Diagrama de caja y bigotes mensual"),
        html.P(
            "Cajas delimitadas por P25 y P75. Bigotes según criterio de Tukey "
            "(1.5 × IQR). Línea central = mediana (P50).",
            style={"fontSize": "13px", "color": CARBON, "opacity": "0.65",
                   "marginBottom": "12px"},
        ),
        dcc.Graph(id="grafico-boxplot"),

        # ── Rosa de vientos ───────────────────────────────────
        seccion_titulo("Rosa de los vientos"),
        html.P(
            "Frecuencia de procedencia del viento según 16 rumbos cardinales "
            "de 22.5° cada uno. Toda la serie histórica.",
            style={"fontSize": "13px", "color": CARBON, "opacity": "0.65",
                   "marginBottom": "12px"},
        ),
        dcc.Graph(id="grafico-rosa"),

        # ── Correlación Pearson ───────────────────────────────
        seccion_titulo("Correlación de Pearson — UES vs EEP",
                       color=VERDE),
        html.P(
            "Dispersión inter-estacional para la variable seleccionada. "
            "Coeficiente r calculado sobre timestamps exactamente coincidentes.",
            style={"fontSize": "13px", "color": CARBON, "opacity": "0.65",
                   "marginBottom": "12px"},
        ),
        dcc.Graph(id="grafico-pearson"),
    ],
)


# ════════════════════════════════════════════════════════════
# CALLBACKS
# ════════════════════════════════════════════════════════════

@callback(
    Output("fila-kpis", "children"),
    Output("grafico-tendencia", "figure"),
    Output("grafico-histograma", "figure"),
    Output("grafico-boxplot", "figure"),
    Output("grafico-rosa", "figure"),
    Output("grafico-pearson", "figure"),
    Input("sel-estacion", "value"),
    Input("sel-variable-meteo", "value"),
)
def actualizar_todos(estacion, variable):
    """
    Callback principal: se ejecuta cada vez que el usuario cambia
    la estación o la variable. Actualiza simultáneamente los 6
    elementos de la página (KPIs + 5 gráficos).
    """
    df     = obtener_df_estacion(estacion)
    stats  = obtener_stats_estacion(estacion)
    label  = VARIABLES_METEO_LABELS.get(variable, variable)
    color  = AZUL if estacion == "UES" else VERDE

    # Verificar que la variable existe en esta estación
    if variable not in df.columns or "HISTORICO" not in stats:
        empty = go.Figure()
        return [], empty, empty, empty, empty, empty

    # ── KPIs del histórico ────────────────────────────────────
    s_hist = stats["HISTORICO"].get(variable, {})
    kpis = html.Div(
        style={"display": "flex", "gap": "16px", "width": "100%"},
        children=[
            tarjeta_kpi("Media histórica",  s_hist.get("media",   0), color=color),
            tarjeta_kpi("Mínimo histórico", s_hist.get("minimo",  0), color=VERDE),
            tarjeta_kpi("Máximo histórico", s_hist.get("maximo",  0), color=NARANJA),
            tarjeta_kpi("Desv. estándar",   s_hist.get("desv_std",0), color=DORADO),
            tarjeta_kpi("Registros (n)",    s_hist.get("n",        0), color=CARBON),
        ],
    )

    # ── 5 Gráficos ────────────────────────────────────────────
    f_tendencia  = fig_tendencia_mensual(stats, variable, label, color)
    f_histograma = fig_histograma(df, variable, label, color)
    f_boxplot    = fig_boxplot_mensual(df, stats, variable, label, color)
    f_rosa       = fig_rosa_vientos(df, color)
    f_pearson    = fig_dispersion_pearson(variable, label)

    return kpis, f_tendencia, f_histograma, f_boxplot, f_rosa, f_pearson
