def test_ct_012_nome_origem_destino_validos(client, relogio_fixo, payload_viagem):
    resposta = client.post(
        "/api/v1/viagens",
        json=payload_viagem(
            motorista_nome="Pedro",
            origem="Recife",
            destino="Salvador",
        ),
    )

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["motorista_nome"] == "Pedro"
    assert corpo["origem"] == "Recife"
    assert corpo["destino"] == "Salvador"


def test_ct_013_campos_com_espacos_normalizados(client, relogio_fixo, payload_viagem):
    resposta = client.post(
        "/api/v1/viagens",
        json=payload_viagem(
            motorista_nome="  Pedro  ",
            origem="  Recife  ",
            destino="  Salvador  ",
        ),
    )

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["motorista_nome"] == "Pedro"
    assert corpo["origem"] == "Recife"
    assert corpo["destino"] == "Salvador"


def test_ct_016_motorista_nome_vazio(client, relogio_fixo, payload_viagem):
    resposta = client.post(
        "/api/v1/viagens",
        json=payload_viagem(motorista_nome=""),
    )

    assert resposta.status_code == 422
    assert any(e["campo"] == "motorista_nome" for e in resposta.json()["erros"])


def test_ct_017_origem_vazia_retorna_422(client, relogio_fixo, payload_viagem):
    resposta = client.post(
        "/api/v1/viagens",
        json=payload_viagem(origem=""),
    )

    assert resposta.status_code == 422
    assert any(e["campo"] == "origem" for e in resposta.json()["erros"])


def test_ct_018_destino_vazio_retorna_422(client, relogio_fixo, payload_viagem):
    resposta = client.post(
        "/api/v1/viagens",
        json=payload_viagem(destino=""),
    )

    assert resposta.status_code == 422
    assert any(e["campo"] == "destino" for e in resposta.json()["erros"])


def test_ct_019_origem_destino_iguais(client, relogio_fixo, payload_viagem):
    resposta = client.post(
        "/api/v1/viagens",
        json=payload_viagem(origem="Recife", destino="Recife")
    )

    assert resposta.status_code == 422
    assert any(e["campo"] == "destino" for e in resposta.json()["erros"])