import pytest

COTACOES = "api/v1/cotacoes"
VIAGENS = "api/v1/viagens"

@pytest.mark.xfail(strict=True, reason="DEF-05: adicional de carga perigosa aplicado também à carga e descarga")
def test_frete_carreta_carga_perigosa(client, payload_cotacao):
    resposta = client.post(
        COTACOES,
        json=payload_cotacao(
            tipo_veiculo="CARRETA",
            distancia_km=100,
            peso_carga_kg=10000,
            carga_perigosa=True,
        ),
    )

    assert resposta.status_code == 200
    corpo = resposta.json()

    # 490 + (20% de 490) + 260 = 848
    assert corpo["frete_minimo"] == "848.00"
    assert corpo["pedagio"] == "0.00"
    assert corpo["valor_total"] == "848.00"


def test_rev_02_criar_viagem(client, relogio_fixo, payload_viagem):
    resposta = client.post(
        VIAGENS,
        json=payload_viagem(
            tipo_veiculo="CARRETA",
            distancia_km=500,
            peso_carga_kg=20000,
            placa="QWE4R56",
            motorista_nome="Carlos Souza",
            motorista_cpf="529.982.247-25",
            data_partida="2026-12-28",
        ),
    )

    assert resposta.status_code == 201

    corpo = resposta.json()

    assert corpo["id"] > 0
    assert corpo["status"] == "AGENDADA"
    assert corpo["tipo_veiculo"] == "CARRETA"

    assert corpo["placa"] == "QWE4R56"
    assert corpo["motorista_cpf"] == "52998224725"

    assert corpo["frete_minimo"] == "2710.00"
    assert corpo["valor_total"] == "2710.00"


def test_listar_viagens_retorna_a_viagem_criada(client, criar_viagem):
    viagem = criar_viagem()
    resposta = client.get(VIAGENS)

    assert resposta.status_code == 200
    corpo = resposta.json()

    assert corpo["total_itens"] == 1
    assert [v["id"] for v in corpo["itens"]] == [viagem["id"]]


# Revisão 04: impede cancelamento de viagem em trânsito
@pytest.mark.xfail(strict=True, reason="DEF-11: viagem EM_TRANSITO pode ser cancelada (RN09: só AGENDADA cancela)")
def test_rev_04_nao_cancela_viagem_em_transito(client, viagem_em_status, verificar_erro):
    # Cria uma viagem que já esteja em trânsito
    viagem_id = viagem_em_status("EM_TRANSITO")

    # Tenta cancelar a viagem
    resposta = client.patch(
        f"{VIAGENS}/{viagem_id}/status",
        json={"status": "CANCELADA"}
    )

    # Verifica se a API rejeitou a transição
    verificar_erro(resposta, 409, "status")

    # Confirma que o status original foi preservado
    consulta = client.get(f"{VIAGENS}/{viagem_id}")

    assert consulta.status_code == 200
    assert consulta.json()["status"] == "EM_TRANSITO"


@pytest.mark.parametrize("placa", ["ABC1234", "ABC1D23"])
def test_placas_validas(criar_viagem, placa):
    viagem = criar_viagem(placa=placa)
    assert viagem["placa"] == placa


@pytest.mark.parametrize("placa", ["AB12345", "ABC123", "1234567"])
def test_placas_invalidas(client, relogio_fixo, payload_viagem, placa):
    resposta = client.post(
        VIAGENS,
        json=payload_viagem(placa=placa),
    )

    assert resposta.status_code == 422
    assert any(e["campo"] == "placa" for e in resposta.json()["erros"])


def test_cpf_valido_e_aceito(criar_viagem):
    # CPF válido utilizado sem mock da função de validação.
    viagem = criar_viagem(
        motorista_cpf="529.982.247-25"
    )

    assert viagem["motorista_cpf"] == "52998224725"


def test_peso_maximo_carreta(client, relogio_fixo, payload_viagem):
    resposta = client.post(
        VIAGENS,
        json=payload_viagem(
            tipo_veiculo="CARRETA",
            peso_carga_kg=33001,
        )
    )

    assert resposta.status_code == 422
    assert any(e["campo"] == "peso_carga_kg" for e in resposta.json()["erros"])


def test_tipo_veiculo_invalido(client, payload_cotacao):
    resposta = client.post(
        COTACOES,
        json=payload_cotacao(
            tipo_veiculo="CAMINHONETE",
        )
    )

    assert resposta.status_code == 422
    dados = resposta.json()

    assert isinstance(dados["erros"], list)
    assert any(e["campo"] == "tipo_veiculo" for e in dados["erros"])