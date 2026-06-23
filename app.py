# ============================================================
# APP.PY — OBSERVATORIO 7GT
# ------------------------------------------------------------
# Archivo principal. Define la app Dash con sistema multipágina
# (dash.register_page) y la barra de navegación compartida.
#
# Cada página real vive en pages/:
#   pages/home.py            → "/"
#   pages/meteorologico.py   → "/meteorologico"
#   pages/fotovoltaico.py    → "/fotovoltaico"
# ============================================================

import dash
from dash import Dash, html, dcc, page_container

app = Dash(
    __name__,
    use_pages=True,            # activa el sistema multipágina
    suppress_callback_exceptions=True,
)
app.title = "Observatorio 7GT"
server = app.server   # necesario para despliegue (gunicorn, render.com, etc.)


def barra_navegacion():
    """
    Construye la barra de navegación superior, compartida por
    las 3 páginas. Resalta la pestaña activa según la URL actual
    usando el callback de abajo.
    """
    return html.Div(
        className="navbar-observatorio",
        children=[
            dcc.Link("Observatorio 7GT", href="/", className="navbar-logo"),
            html.Div(
                className="navbar-links",
                children=[
                    dcc.Link("Inicio", href="/", id="nav-home"),
                    dcc.Link("Meteorológica", href="/meteorologico", id="nav-meteo"),
                    dcc.Link("Fotovoltaica", href="/fotovoltaico", id="nav-fv"),
                ],
            ),
        ],
    )


app.layout = html.Div(
    children=[
        dcc.Location(id="url-actual"),
        barra_navegacion(),
        # page_container es el espacio donde Dash inyecta automáticamente
        # el contenido de la página correspondiente a la URL visitada
        page_container,
    ]
)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8050)