import pytest


def test_ct_001_placa_mercosul_valida(client, relogio_fixo, payload_viagem):
    resposta = client.post("/api/v1/viagens", json=payload_viagem(placa="ABC1D23"))

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["placa"] == "ABC1D23"
    assert corpo["status"] == "AGENDADA"


def test_ct_002_placa_antiga_com_hifen_normalizada(client, relogio_fixo, payload_viagem):
    resposta = client.post("/api/v1/viagens", json=payload_viagem(placa="ABC-1234"))

    assert resposta.status_code == 201
    assert resposta.json()["placa"] == "ABC1234"


@pytest.mark.xfail(reason="DEF-01: normalizar_placa não converte letras minúsculas para maiúsculas")
def test_ct_003_placa_minuscula_normalizada(client, relogio_fixo, payload_viagem):
    resposta = client.post("/api/v1/viagens", json=payload_viagem(placa="abc1234"))

    assert resposta.status_code == 201
    assert resposta.json()["placa"] == "ABC1234"


def test_ct_004_placa_com_espacos_nas_pontas_normalizada(client, relogio_fixo, payload_viagem):
    resposta = client.post("/api/v1/viagens", json=payload_viagem(placa="ABC1D23  "))

    assert resposta.status_code == 201
    assert resposta.json()["placa"] == "ABC1D23"


def test_ct_005_placa_formato_invalido(client, relogio_fixo, payload_viagem):
    resposta = client.post("/api/v1/viagens", json=payload_viagem(placa="AB12345"))

    assert resposta.status_code == 422
    erros = resposta.json()["erros"]
    assert any(e["campo"] == "placa" for e in erros)