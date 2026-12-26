"""Secuencias de reruns del menú lateral contra la URL ``?vista=``.

Si la sincronización estuviera rota, estas pruebas fallan: cada una afirma qué
vista queda activa después de cada interacción. La línea base roja se obtuvo
sobre la lógica anterior, donde el segundo clic seguido no cambiaba de vista.
"""

from dashboard.navegacion import (
    CLAVE_MENU,
    adoptar_vista_de_url,
    publicar_vista_en_url,
)

OPERACIONAL = "Vista Operacional"
GUARDIA = "Modo Guardia"
SLUGS = {"operacional": OPERACIONAL, "guardia": GUARDIA}
POR_VISTA = {v: k for k, v in SLUGS.items()}


def _rerun(estado, url, clic=None):
    """Un rerun completo de app.py: clic, URL, widget y escritura de la URL."""
    if clic is not None:
        # Streamlit aplica el valor del widget antes de correr el script.
        estado[CLAVE_MENU] = clic
    adoptar_vista_de_url(estado, url.get("vista", ""), SLUGS)
    estado.setdefault(CLAVE_MENU, OPERACIONAL)
    publicar_vista_en_url(estado, url, POR_VISTA[estado[CLAVE_MENU]])
    return estado[CLAVE_MENU]


def test_cada_clic_seguido_cambia_de_vista_a_la_primera():
    estado, url = {}, {"vista": "operacional"}
    assert _rerun(estado, url) == OPERACIONAL

    for destino in (GUARDIA, OPERACIONAL, GUARDIA, OPERACIONAL):
        assert _rerun(estado, url, clic=destino) == destino
        assert url["vista"] == POR_VISTA[destino]


def test_el_enlace_directo_abre_la_vista_pedida():
    estado, url = {}, {"vista": "guardia"}
    assert _rerun(estado, url) == GUARDIA


def test_una_url_cambiada_desde_afuera_manda_en_el_rerun_siguiente():
    """No cubre el botón atrás real: el navegador cambia la URL sin rerun."""
    estado, url = {}, {"vista": "operacional"}
    _rerun(estado, url)
    _rerun(estado, url, clic=GUARDIA)

    url["vista"] = "operacional"

    assert _rerun(estado, url) == OPERACIONAL


def test_un_clic_despues_de_un_cambio_externo_entra_a_la_primera():
    estado, url = {}, {"vista": "operacional"}
    _rerun(estado, url)
    _rerun(estado, url, clic=GUARDIA)
    url["vista"] = "operacional"
    _rerun(estado, url)

    assert _rerun(estado, url, clic=GUARDIA) == GUARDIA


def test_un_slug_desconocido_no_mueve_el_menu():
    estado, url = {}, {"vista": "operacional"}
    _rerun(estado, url)
    url["vista"] = "no-existe"

    assert _rerun(estado, url) == OPERACIONAL


# ── Volcán, pestaña y marca de inicio en la URL ──────────────────────────────

from datetime import datetime, timedelta, timezone  # noqa: E402

AHORA = datetime(2026, 12, 25, 18, 0, tzinfo=timezone.utc)


def test_enlace_de_pantalla_completa_conserva_lo_que_se_mira():
    from dashboard.navegacion import consulta_url
    q = consulta_url({"vista": "guardia", "volcan": "Nevados de Chillán",
                      "inicio": "20261225T1700Z", "tv": "1"},
                     poner={"vista": "evento", "fullscreen": "1"}, quitar=("tv",))
    assert q == ("vista=evento&volcan=Nevados%20de%20Chill%C3%A1n"
                 "&inicio=20261225T1700Z&fullscreen=1")


def test_la_marca_de_inicio_viaja_en_la_url():
    from dashboard.navegacion import adoptar_inicio_de_url, publicar_inicio_en_url
    marca = AHORA - timedelta(hours=1, minutes=3)
    url = {"volcan": "Lascar"}
    publicar_inicio_en_url({"event_start_Lascar": marca}, url, "Lascar")
    assert url["inicio"] == "20261225T1657Z"

    estado = {}                               # pestaña nueva: sesión vacía
    adoptar_inicio_de_url(estado, url, "Lascar", ahora=AHORA)
    assert estado["event_start_Lascar"] == marca
    # Al pasar a un volcán sin marca, la URL no puede arrastrar la del otro.
    publicar_inicio_en_url(estado, url, "Villarrica")
    assert "inicio" not in url


def test_una_marca_ilegible_o_futura_se_ignora():
    from dashboard.navegacion import adoptar_inicio_de_url
    for malo in ("ayer", "20261225", "20271225T1700Z", ""):
        estado = {}
        adoptar_inicio_de_url(estado, {"volcan": "Lascar", "inicio": malo},
                              "Lascar", ahora=AHORA)
        assert estado == {}, malo


def test_la_marca_de_un_volcan_no_se_le_pone_a_otro():
    from dashboard.navegacion import adoptar_inicio_de_url
    estado = {}
    adoptar_inicio_de_url(estado, {"volcan": "Lascar", "inicio": "20261225T1700Z"},
                          "Villarrica", ahora=AHORA)
    assert estado == {}


def test_volcan_de_la_url_se_reconoce_sin_tilde_ni_mayusculas():
    from dashboard.navegacion import volcan_de_url
    nombres = ["Villarrica", "Lascar", "Nevados de Chillan"]
    assert volcan_de_url({"volcan": "Láscar"}, nombres) == "Lascar"
    assert volcan_de_url({"volcan": "nevados de chillán"}, nombres) == "Nevados de Chillan"
    assert volcan_de_url({"volcan": "Lastarria"}, nombres) is None
    assert volcan_de_url({}, nombres) is None


PESTANAS = {"diaria": "🔭 Vigilancia diaria", "volcan": "🔬 Volcán"}


def test_la_pestana_vuelve_desde_la_url_y_el_clic_le_gana():
    from dashboard.navegacion import adoptar_pestana_de_url, publicar_pestana_en_url
    estado = {}
    url = {"pestana": "volcan"}
    adoptar_pestana_de_url(estado, url, "g", PESTANAS)
    assert estado["_pestana_elegida_g"] == PESTANAS["volcan"]
    # El operador vuelve a la primera: la URL vieja no puede pisar su clic.
    estado["_pestana_elegida_g"] = PESTANAS["diaria"]
    adoptar_pestana_de_url(estado, url, "g", PESTANAS)
    publicar_pestana_en_url(estado, url, "g", PESTANAS)
    assert estado["_pestana_elegida_g"] == PESTANAS["diaria"]
    assert url["pestana"] == "diaria"


def test_enlace_con_volcan_abre_su_pestana_pero_el_menu_no():
    from dashboard.navegacion import adoptar_pestana_de_url
    estado = {}
    _rerun(estado, {"vista": "guardia", "volcan": "Lascar"})   # entró por enlace
    adoptar_pestana_de_url(estado, {"volcan": "Lascar"}, "g", PESTANAS,
                           con_volcan="volcan")
    assert estado["_pestana_elegida_g"] == PESTANAS["volcan"]

    estado, url = {}, {"vista": "operacional", "volcan": "Lascar"}
    _rerun(estado, url)
    _rerun(estado, url, clic=GUARDIA)                          # entró por el menú
    adoptar_pestana_de_url(estado, url, "g", PESTANAS, con_volcan="volcan")
    assert "_pestana_elegida_g" not in estado


def test_cambiar_de_vista_por_el_menu_suelta_la_pestana_de_la_otra():
    estado, url = {}, {"vista": "operacional", "pestana": "zona",
                       "inicio": "20261225T1700Z", "volcan": "Lascar"}
    _rerun(estado, url)
    assert url["pestana"] == "zona"
    _rerun(estado, url, clic=GUARDIA)
    assert "pestana" not in url and "inicio" not in url
    assert url["volcan"] == "Lascar"
