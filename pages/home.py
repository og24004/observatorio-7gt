# ============================================================
# PAGES/HOME.PY — Página de inicio del Observatorio 7GT
# ============================================================

import dash
from dash import html, dcc, register_page

register_page(__name__, path="/", name="Inicio")


def horizonte_svg():
    """
    Línea de horizonte — el elemento "signature" del diseño.
    Paneles solares a la izquierda fusionándose con una estación
    meteorológica (anemómetro) a la derecha, trazo fino dorado.
    """
    return html.Div(
        className="horizonte-container",
        children=[
            dcc.Markdown(
                """
                <svg viewBox="0 0 900 140" xmlns="http://www.w3.org/2000/svg" style="width:100%; height:auto;">
                  <line x1="20" y1="120" x2="880" y2="120" stroke="#2A2A28" stroke-width="1.2" opacity="0.4"/>

                  <!-- Paneles solares (izquierda) -->
                  <g stroke="#D4A23A" stroke-width="1.6" fill="none">
                    <polygon points="60,120 120,120 110,85 70,85" />
                    <line x1="70" y1="85" x2="60" y2="120" />
                    <line x1="85" y1="85" x2="78" y2="120" />
                    <line x1="100" y1="85" x2="96" y2="120" />
                    <polygon points="140,120 210,120 198,80 152,80" />
                    <line x1="152" y1="80" x2="140" y2="120" />
                    <line x1="170" y1="80" x2="163" y2="120" />
                    <line x1="188" y1="80" x2="184" y2="120" />
                  </g>

                  <!-- Sol -->
                  <circle cx="270" cy="55" r="16" fill="none" stroke="#E8762C" stroke-width="1.6"/>
                  <g stroke="#E8762C" stroke-width="1.4">
                    <line x1="270" y1="28" x2="270" y2="18"/>
                    <line x1="270" y1="92" x2="270" y2="82"/>
                    <line x1="297" y1="55" x2="307" y2="55"/>
                    <line x1="243" y1="55" x2="233" y2="55"/>
                  </g>

                  <!-- Estación meteorológica (derecha) -->
                  <g stroke="#1B3A5C" stroke-width="1.6" fill="none">
                    <line x1="720" y1="120" x2="720" y2="55"/>
                    <line x1="700" y1="65" x2="740" y2="45"/>
                    <line x1="700" y1="45" x2="740" y2="65"/>
                    <circle cx="720" cy="55" r="3" fill="#1B3A5C"/>
                    <circle cx="700" cy="65" r="2.5" fill="#1B3A5C"/>
                    <circle cx="740" cy="45" r="2.5" fill="#1B3A5C"/>
                    <circle cx="700" cy="45" r="2.5" fill="#1B3A5C"/>
                    <circle cx="740" cy="65" r="2.5" fill="#1B3A5C"/>
                  </g>
                  <line x1="800" y1="120" x2="800" y2="70" stroke="#1B3A5C" stroke-width="1.6"/>
                  <polygon points="800,70 793,85 807,85" fill="none" stroke="#1B3A5C" stroke-width="1.4"/>
                </svg>
                """,
                dangerously_allow_html=True,
            ),
        ],
    )


layout = html.Div(
    style={"maxWidth": "980px", "margin": "0 auto", "padding": "50px 24px 80px 24px"},
    children=[

        horizonte_svg(),

        html.H1(
            "Observatorio 7GT",
            style={
                "textAlign": "center", "fontSize": "48px",
                "color": "#1B3A5C", "margin": "10px 0 6px 0",
            },
        ),
        html.P(
            "Métodos Numéricos — Análisis de Datos Ambientales y Energéticos",
            style={
                "textAlign": "center", "fontSize": "16px",
                "color": "#2A2A28", "opacity": "0.75", "margin": "0 0 40px 0",
            },
        ),

        # ── Descripción del proyecto ──────────────────────────
        html.Div(
            style={
                "border": "1px solid #2A2A28", "borderRadius": "4px",
                "padding": "28px 32px", "backgroundColor": "#ffffff",
                "marginBottom": "32px",
            },
            children=[
                html.H3("Sobre el proyecto", style={"marginTop": "0", "color": "#1B3A5C"}),
                html.P(
                    "Este sitio presenta la réplica funcional de los entornos analíticos "
                    "de WeatherLink Pro y un sistema de monitoreo fotovoltaico, desarrollada "
                    "íntegramente con algoritmos numéricos programados desde cero — sin "
                    "funciones estadísticas de caja negra. Incluye curación de datos, "
                    "interpolación, motor estadístico descriptivo, y visualizaciones "
                    "interactivas para dos estaciones meteorológicas (7GT-UES y 7GT-EEP) "
                    "y una planta de generación solar con cuatro años de registros históricos.",
                    style={"lineHeight": "1.7", "color": "#2A2A28"},
                ),
            ],
        ),

        # ── Integrantes ────────────────────────────────────────
        html.Div(
            style={
                "border": "1px solid #2A2A28", "borderRadius": "4px",
                "padding": "28px 32px", "backgroundColor": "#ffffff",
                "marginBottom": "48px",
            },
            children=[
                html.H3("Integrantes", style={"marginTop": "0", "color": "#1B3A5C"}),
                html.P(
                    "- Orellana García, Sergio Alejandro - OG24004 \n- Aquino González, Fausto Isaías - AG24017" \
                    "\n- Rivera Ayala, Roberto Alessandro - RA22029\n- Barrera Polanco,Edgar Jose - BP23009" \
                    "\n- Rodriguez Sandoval, Nelson Eduardo- RS23029",
                    style={"fontFamily": "'IBM Plex Mono', monospace",
                           "fontSize": "15px", "color": "#2A2A28"},
                ),
                html.P(
                    "Asignatura: Métodos Numéricos — Periodo 2025-2026",
                    style={"fontSize": "13px", "color": "#2A2A28", "opacity": "0.65"},
                ),
            ],
        ),

        # ── Botones grandes de navegación ─────────────────────
        html.Div(
            style={
                "display": "grid",
                "gridTemplateColumns": "1fr 1fr",
                "gap": "24px",
            },
            children=[
                dcc.Link(
                    href="/meteorologico",
                    className="tarjeta-seccion tarjeta-meteo",
                    children=[
                        html.Span("☁", className="tarjeta-icono"),
                        html.H2("Meteorológica", className="tarjeta-titulo"),
                        html.P(
                            "Estaciones 7GT-UES y 7GT-EEP — temperatura, humedad, "
                            "presión, viento y radiación solar. Histogramas, boxplots, "
                            "rosa de los vientos y correlación inter-estacional.",
                            className="tarjeta-subtitulo",
                        ),
                    ],
                ),
                dcc.Link(
                    href="/fotovoltaico",
                    className="tarjeta-seccion tarjeta-fv",
                    children=[
                        html.Span("☀", className="tarjeta-icono"),
                        html.H2("Fotovoltaica", className="tarjeta-titulo"),
                        html.P(
                            "Planta solar 2023–2026 — irradiancia, generación de "
                            "potencia y energía por inversor. Cuatro años de "
                            "registros históricos curados e interpolados.",
                            className="tarjeta-subtitulo",
                        ),
                    ],
                ),
            ],
        ),
    ],
)