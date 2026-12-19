COTACOES = "/api/v1/cotacoes"


def test_ct_035_pracas_acima_do_limite_sao_rejeitadas(client, payload_cotacao, verificar_erro):
    # Premissa LAC-01: valor fora de 0 a 50 gera 422 com erro no campo
    resposta = client.post(COTACOES, json=payload_cotacao(peso_carga_kg=1000, pracas_pedagio=51))

    verificar_erro(resposta, 422, "pracas_pedagio")


def test_ct_090_pedagio_do_vuc_usa_2_eixos(client, payload_cotacao):
    resposta = client.post(
        COTACOES,
        json=payload_cotacao(tipo_veiculo="VUC", distancia_km=100, peso_carga_kg=1000, pracas_pedagio=1),
    )

    # frete: 2,10 x 100 + 80 = 290,00 | pedágio: 7,40 x 2 x 1 = 14,80
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["frete_minimo"] == "290.00"
    assert corpo["pedagio"] == "14.80"
    assert corpo["valor_total"] == "304.80"


def test_ct_091_pedagio_do_toco_usa_2_eixos(client, payload_cotacao):
    resposta = client.post(
        COTACOES,
        json=payload_cotacao(tipo_veiculo="TOCO", distancia_km=100, peso_carga_kg=1000, pracas_pedagio=1),
    )

    # frete: 2,80 x 100 + 120 = 400,00 | pedágio: 7,40 x 2 x 1 = 14,80
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["frete_minimo"] == "400.00"
    assert corpo["pedagio"] == "14.80"
    assert corpo["valor_total"] == "414.80"


def test_ct_092_pracas_omitidas_equivalem_a_zero(client, payload_cotacao):
    resposta = client.post(COTACOES, json=payload_cotacao(peso_carga_kg=1000))

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["pracas_pedagio"] == 0
    assert corpo["pedagio"] == "0.00"
    assert corpo["valor_total"] == corpo["frete_minimo"] == "530.00"


def test_ct_093_cinquenta_pracas_e_o_limite_aceito(client, payload_cotacao):
    resposta = client.post(COTACOES, json=payload_cotacao(peso_carga_kg=1000, pracas_pedagio=50))

    # frete: 530,00 | pedágio: 7,40 x 3 eixos x 50 praças = 1110,00
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["pedagio"] == "1110.00"
    assert corpo["valor_total"] == "1640.00"


def test_ct_094_pracas_negativas_sao_rejeitadas(client, payload_cotacao, verificar_erro):
    resposta = client.post(COTACOES, json=payload_cotacao(peso_carga_kg=1000, pracas_pedagio=-1))

    verificar_erro(resposta, 422, "pracas_pedagio")
