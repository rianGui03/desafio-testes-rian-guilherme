import re
from datetime import datetime

import pytest

COTACOES = "/api/v1/cotacoes"
VIAGENS = "/api/v1/viagens"
FORMATO_DINHEIRO = re.compile(r"^\d+\.\d{2}$")


# ---------------------------------------------------------------- RF01: cotar frete

def test_ct_056_cotacao_nao_cria_viagem(client, payload_cotacao):
    resposta = client.post(COTACOES, json=payload_cotacao(peso_carga_kg=8000, pracas_pedagio=2))

    assert resposta.status_code == 200
    listagem = client.get(VIAGENS).json()
    assert listagem["total_itens"] == 0
    assert listagem["itens"] == []


@pytest.mark.parametrize("campo", ["tipo_veiculo", "distancia_km", "peso_carga_kg"])
def test_ct_098_campos_obrigatorios_ausentes_na_cotacao(client, payload_cotacao, verificar_erro, campo):
    payload = payload_cotacao()
    del payload[campo]

    resposta = client.post(COTACOES, json=payload)

    verificar_erro(resposta, 422, campo)


def test_ct_099_tipo_incompativel_na_cotacao(client, payload_cotacao, verificar_erro):
    resposta = client.post(COTACOES, json=payload_cotacao(distancia_km="abc"))

    verificar_erro(resposta, 422, "distancia_km")


def test_ct_100_resposta_da_cotacao_traz_campos_padrao_e_dinheiro_com_duas_casas(client, payload_cotacao):
    resposta = client.post(COTACOES, json=payload_cotacao(peso_carga_kg=8000))

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert {"tipo_veiculo", "distancia_km", "carga_perigosa", "pracas_pedagio",
            "frete_minimo", "pedagio", "valor_total"} <= set(corpo)
    assert corpo["carga_perigosa"] is False
    assert corpo["pracas_pedagio"] == 0
    for campo in ("frete_minimo", "pedagio", "valor_total"):
        assert FORMATO_DINHEIRO.match(corpo[campo]), corpo[campo]


# ---------------------------------------------------------------- RF02: agendar viagem

def test_ct_057_agendamento_valido(client, relogio_fixo, payload_viagem):
    resposta = client.post(VIAGENS, json=payload_viagem())

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert isinstance(corpo["id"], int)
    assert corpo["status"] == "AGENDADA"
    # TRUCK, 100 km, sem adicionais: 3,50 x 100 + 180,00 = 530,00
    assert corpo["frete_minimo"] == "530.00"
    assert corpo["pedagio"] == "0.00"
    assert corpo["valor_total"] == "530.00"
    # Premissa LAC-02: criada_em é data e hora em ISO 8601
    datetime.fromisoformat(corpo["criada_em"])


def test_ct_101_ids_sao_sequenciais(client, relogio_fixo, criar_viagem):
    primeira = criar_viagem(data_partida="2026-12-20")
    segunda = criar_viagem(data_partida="2026-12-21")

    # Premissa LAC-03: não depende do valor absoluto do id
    assert segunda["id"] == primeira["id"] + 1


@pytest.mark.parametrize(
    "campo",
    ["tipo_veiculo", "distancia_km", "peso_carga_kg", "placa", "motorista_nome",
     "motorista_cpf", "origem", "destino", "data_partida"],
)
def test_ct_102_campos_obrigatorios_ausentes_no_agendamento(
    client, relogio_fixo, payload_viagem, verificar_erro, campo
):
    payload = payload_viagem()
    del payload[campo]

    resposta = client.post(VIAGENS, json=payload)

    verificar_erro(resposta, 422, campo)


def test_ct_103_varios_campos_invalidos_geram_uma_entrada_por_campo(
    client, relogio_fixo, payload_viagem, verificar_erro
):
    resposta = client.post(VIAGENS, json=payload_viagem(placa="AB12345", motorista_cpf="123"))

    verificar_erro(resposta, 422)
    campos = [e["campo"] for e in resposta.json()["erros"]]
    assert sorted(campos) == ["motorista_cpf", "placa"]


def test_ct_104_valores_da_viagem_seguem_as_regras_da_cotacao(client, relogio_fixo, payload_viagem, payload_cotacao):
    dados = {"tipo_veiculo": "TRUCK", "distancia_km": 100, "peso_carga_kg": 8000, "pracas_pedagio": 2}

    viagem = client.post(VIAGENS, json=payload_viagem(**dados)).json()
    cotacao = client.post(COTACOES, json=payload_cotacao(**dados)).json()

    # 3,50 x 100 + 180,00 = 530,00 | pedágio: 7,40 x 3 eixos x 2 praças = 44,40
    assert viagem["frete_minimo"] == cotacao["frete_minimo"] == "530.00"
    assert viagem["pedagio"] == cotacao["pedagio"] == "44.40"
    assert viagem["valor_total"] == cotacao["valor_total"] == "574.40"


def test_ct_105_resposta_ecoa_os_campos_recebidos_e_aplica_padroes(client, relogio_fixo, payload_viagem):
    payload = payload_viagem(carga_perigosa=False)
    for campo_opcional in ("motorista_mopp", "pracas_pedagio"):
        del payload[campo_opcional]

    resposta = client.post(VIAGENS, json=payload)

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["motorista_mopp"] is False
    assert corpo["pracas_pedagio"] == 0
    for campo in ("tipo_veiculo", "peso_carga_kg", "origem", "destino", "data_partida", "motorista_nome"):
        assert corpo[campo] == payload[campo]
    assert corpo["distancia_km"] == payload["distancia_km"]
