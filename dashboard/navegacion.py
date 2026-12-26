"""Sincroniza el menú lateral con el parámetro ``?vista=`` de la URL.

Hay dos fuentes de verdad que compiten: el clic del operador en el menú y la
URL (enlace directo, atrás/adelante del navegador). Para decidir cuál manda se
recuerda la última URL conocida: si la URL no coincide, cambió desde afuera.

Son funciones sobre mapeos para poder probar la secuencia de reruns completa
sin levantar Streamlit, que es donde vive este tipo de error.

Límite conocido: el botón Atrás del navegador cambia la URL y deja la misma vista
(reproducido en Chrome, Streamlit 1.56, 26-12-2026). El código de Streamlit en el navegador guarda
su propia copia de los parámetros y, al ir atrás, pide un rerun con ESA copia, no con
la dirección nueva: aquí llega la URL vieja y no hay cambio que adoptar. Recargar la
página al ir atrás tampoco basta: cada escritura de `vista`, `volcan` o `pestana` agrega
una entrada al historial, y al recargar una dirección incompleta la app la completa,
agrega otra entrada y Atrás queda atrapado. Requiere rediseñar cómo se escribe la URL.
"""

from __future__ import annotations

import unicodedata
from collections.abc import Iterable, Mapping, MutableMapping
from datetime import datetime, timezone
from urllib.parse import quote

CLAVE_MENU = "nav_page"
CLAVE_ULTIMA_URL = "__last_url_vista"
CLAVE_POR_ENLACE = "__entro_por_enlace"
FORMATO_INICIO = "%Y%m%dT%H%MZ"
# Parámetros que sólo valen en la vista que los escribió. `volcan` no está:
# seguir mirando el mismo volcán al cambiar de vista es lo que se espera.
PARAMS_DE_VISTA = ("pestana", "inicio")


def adoptar_vista_de_url(
    estado: MutableMapping,
    url_vista: str,
    slugs: Mapping[str, str],
) -> None:
    """Si la URL cambió desde afuera, el menú la sigue. Va antes del widget."""
    url = url_vista.lower()
    if url != estado.get(CLAVE_ULTIMA_URL, "") and url in slugs:
        estado[CLAVE_MENU] = slugs[url]
        estado[CLAVE_POR_ENLACE] = True
    estado[CLAVE_ULTIMA_URL] = url


def publicar_vista_en_url(
    estado: MutableMapping,
    query_params: MutableMapping,
    slug: str | None,
) -> None:
    """Escribe en la URL la vista elegida en el menú. Va después del widget."""
    anterior = query_params.get("vista")
    if slug and anterior != slug:
        if anterior:
            for p in PARAMS_DE_VISTA:
                if p in query_params:
                    del query_params[p]
        estado[CLAVE_POR_ENLACE] = False
        query_params["vista"] = slug
        # Sin esto, el rerun siguiente confunde nuestra propia escritura con un
        # cambio externo y le gana al clic: el menú pedía dos clics por cambio.
        estado[CLAVE_ULTIMA_URL] = slug


# ── Lo que se está mirando también va en la URL ──────────────────────────────
#
# Entrar o salir de pantalla completa recarga la página y Streamlit abre una
# sesión nueva: todo lo que vivía sólo en `session_state` se pierde. Con un
# evento marcado en Láscar, la pantalla completa mostraba Villarrica sin marca.
# El volcán, la pestaña y el inicio del evento viajan por eso en la URL.

def consulta_url(params: Mapping, poner: Mapping | None = None,
                 quitar: Iterable[str] = ()) -> str:
    """Querystring con los parámetros actuales, menos `quitar` y más `poner`."""
    q = {k: v for k, v in params.items() if k not in set(quitar)}
    q.update(poner or {})
    return "&".join(f"{k}={quote(str(v))}" for k, v in q.items())


def _plano(texto: str) -> str:
    """Minúsculas y sin tildes: en la URL se escribe "Láscar" o "lascar"."""
    sin = unicodedata.normalize("NFD", str(texto))
    return "".join(c for c in sin if not unicodedata.combining(c)).lower().strip()


def volcan_de_url(query_params: Mapping, nombres: Iterable[str]) -> str | None:
    """Nombre de catálogo del ``?volcan=`` pedido, o None si no está en la lista.

    Coincidencia completa, no parcial: abrir otro volcán por parecido es peor
    que decir que no se encontró.
    """
    pedido = query_params.get("volcan")
    if not pedido:
        return None
    return {_plano(n): n for n in nombres}.get(_plano(pedido))


def _clave_inicio(volcan: str) -> str:
    return f"event_start_{volcan}"


def adoptar_inicio_de_url(estado: MutableMapping, query_params: Mapping,
                          volcan: str, ahora: datetime | None = None) -> None:
    """Recupera la marca de inicio del evento. Una ilegible o futura se ignora."""
    crudo = query_params.get("inicio")
    if (not crudo or _clave_inicio(volcan) in estado
            or volcan_de_url(query_params, [volcan]) is None):
        return
    try:
        inicio = datetime.strptime(crudo, FORMATO_INICIO).replace(tzinfo=timezone.utc)
    except ValueError:
        return
    if inicio <= (ahora or datetime.now(timezone.utc)):
        estado[_clave_inicio(volcan)] = inicio


def publicar_inicio_en_url(estado: Mapping, query_params: MutableMapping,
                           volcan: str) -> None:
    """Escribe la marca de ESTE volcán, o la borra si no tiene."""
    marca = estado.get(_clave_inicio(volcan))
    if marca is None:
        if "inicio" in query_params:
            del query_params["inicio"]
        return
    texto = marca.strftime(FORMATO_INICIO)
    if query_params.get("inicio") != texto:
        query_params["inicio"] = texto


def _clave_pestana(key: str) -> str:
    # La misma clave donde `dashboard/pestanas.py` guarda la elección.
    return f"_pestana_elegida_{key}"


def adoptar_pestana_de_url(estado: MutableMapping, query_params: Mapping,
                           key: str, pestanas: Mapping[str, str],
                           con_volcan: str | None = None) -> None:
    """Abre la pestaña de la URL si el operador todavía no eligió. Va antes de
    crear las pestañas.

    `con_volcan`: pestaña que abre un ENLACE que sólo trae ``volcan``. Entrar
    por el menú con un volcán en la URL no cuenta como pedirla.
    """
    if estado.get(_clave_pestana(key)) is not None:
        return
    slug = query_params.get("pestana")
    if slug not in pestanas:
        pide_volcan = query_params.get("volcan") and estado.get(CLAVE_POR_ENLACE)
        slug = con_volcan if pide_volcan else None
    if slug in pestanas:
        estado[_clave_pestana(key)] = pestanas[slug]


def publicar_pestana_en_url(estado: Mapping, query_params: MutableMapping,
                            key: str, pestanas: Mapping[str, str]) -> None:
    """Escribe en la URL la pestaña elegida. Va después de crear las pestañas."""
    elegida = estado.get(_clave_pestana(key))
    slug = next((s for s, r in pestanas.items() if r == elegida), None)
    if slug and query_params.get("pestana") != slug:
        query_params["pestana"] = slug
