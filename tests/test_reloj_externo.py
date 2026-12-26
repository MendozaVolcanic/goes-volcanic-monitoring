"""El reloj externo no debe lanzar encima de una corrida viva ni duplicar el schedule.

Lanzar con una corrida en espera la reemplazaría (GitHub guarda una sola en
espera por grupo), y lanzar justo después de una corrida gasta minutos sin
traer cuadros nuevos.
"""
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from reloj_externo import FLUJOS, decidir  # noqa: E402

AHORA = datetime(2026, 12, 20, 6, 0, tzinfo=timezone.utc)
DIEZ = timedelta(minutes=8)


def corrida(min_atras, status="completed"):
    t = (AHORA - timedelta(minutes=min_atras)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"id": 1, "status": status, "created_at": t}


def test_lanza_si_la_ultima_es_vieja():
    assert decidir([corrida(240), corrida(500)], AHORA, DIEZ)[0]


def test_no_lanza_si_la_ultima_es_reciente():
    assert not decidir([corrida(3)], AHORA, DIEZ)[0]


def test_no_lanza_con_corrida_en_curso_o_en_espera():
    for st in ("queued", "in_progress", "waiting", "pending"):
        assert not decidir([corrida(30, st), corrida(300)], AHORA, DIEZ)[0]


def test_lanza_sin_historial():
    assert decidir([], AHORA, DIEZ)[0]


def test_animacion_es_horaria():
    assert not decidir([corrida(30)], AHORA, FLUJOS["animation_cache.yml"])[0]
    assert decidir([corrida(60)], AHORA, FLUJOS["animation_cache.yml"])[0]


def test_goes_yml_queda_fuera():
    # Apagado a proposito el 2026-05-15: su unico producto no tiene consumidor.
    assert "goes.yml" not in FLUJOS
