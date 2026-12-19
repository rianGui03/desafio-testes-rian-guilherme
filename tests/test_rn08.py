from datetime import datetime, timezone

import pytest

VIAGENS = "/api/v1/viagens"

# relogio_fixo: 2026-12-18T15:00:00Z, ou seja, 12:00 de 18/12/2026 em Recife (hoje = 2026-12-18)


def test_ct_036_data_de_ontem_e_rejeitada(client, relogio_fixo, payload_viagem, verificar_erro):
    resposta = client.post(VIAGENS, json=payload_viagem(data_partida="2026-12-17"))

    verificar_erro(resposta, 422, "data_partida")


def test_ct_037_data_de_hoje_e_aceita(client, relogio_fixo, payload_viagem):
    resposta = client.post(VIAGENS, json=payload_viagem(data_partida="2026-12-18"))

    assert resposta.status_code == 201
    assert resposta.json()["status"] == "AGENDADA"


@pytest.mark.xfail(reason="DEF-09: a data de hoje + 90 dias é rejeitada (usa >= 90 em vez de > 90)")
def test_ct_038_data_com_90_dias_e_aceita(client, relogio_fixo, payload_viagem):
    resposta = client.post(VIAGENS, json=payload_viagem(data_partida="2027-03-18"))

    assert resposta.status_code == 201
    assert resposta.json()["status"] == "AGENDADA"


def test_ct_039_data_com_91_dias_e_rejeitada(client, relogio_fixo, payload_viagem, verificar_erro):
    resposta = client.post(VIAGENS, json=payload_viagem(data_partida="2027-03-19"))

    verificar_erro(resposta, 422, "data_partida")


@pytest.mark.xfail(reason="DEF-10: 'hoje' é calculado em UTC e não no fuso America/Recife")
def test_ct_095_hoje_em_recife_apos_virada_do_dia_em_utc(client, fixar_relogio, payload_viagem):
    # 2026-12-19T01:00Z = 22:00 de 18/12 em Recife: hoje (em Recife) ainda é 18/12
    fixar_relogio(datetime(2026, 12, 19, 1, 0, 0, tzinfo=timezone.utc))

    resposta = client.post(VIAGENS, json=payload_viagem(data_partida="2026-12-18"))

    assert resposta.status_code == 201


@pytest.mark.xfail(reason="DEF-10: 'hoje' é calculado em UTC e não no fuso America/Recife")
def test_ct_096_hoje_em_recife_antes_da_virada_do_dia_em_utc(client, fixar_relogio, payload_viagem):
    # 2026-12-18T02:30Z = 23:30 de 17/12 em Recife: hoje (em Recife) ainda é 17/12
    fixar_relogio(datetime(2026, 12, 18, 2, 30, 0, tzinfo=timezone.utc))

    resposta = client.post(VIAGENS, json=payload_viagem(data_partida="2026-12-17"))

    assert resposta.status_code == 201


def test_ct_097_data_em_formato_invalido_e_rejeitada(client, relogio_fixo, payload_viagem, verificar_erro):
    resposta = client.post(VIAGENS, json=payload_viagem(data_partida="18/12/2026"))

    verificar_erro(resposta, 422, "data_partida")
