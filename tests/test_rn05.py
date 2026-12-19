import pytest

COTACOES = "/api/v1/cotacoes"


def test_ct_025_distancia_minima_de_1_km_e_aceita(client, payload_cotacao):
    resposta = client.post(
        COTACOES,
        json=payload_cotacao(tipo_veiculo="VUC", distancia_km=1, peso_carga_kg=1000, pracas_pedagio=0),
    )

    # VUC: 2,10 x 1 + 80,00 = 82,10
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["frete_minimo"] == "82.10"
    assert corpo["pedagio"] == "0.00"
    assert corpo["valor_total"] == "82.10"


def test_ct_026_distancia_abaixo_do_minimo_e_rejeitada(client, payload_cotacao, verificar_erro):
    resposta = client.post(COTACOES, json=payload_cotacao(distancia_km=0.9, peso_carga_kg=1000))

    verificar_erro(resposta, 422, "distancia_km")


@pytest.mark.xfail(reason="DEF-07: pedágio do BITREM usa 6 eixos, mas o BITREM tem 7 eixos (RN04/RN07)")
def test_ct_027_distancia_maxima_de_3000_km_e_aceita(client, payload_cotacao):
    resposta = client.post(
        COTACOES,
        json=payload_cotacao(tipo_veiculo="BITREM", distancia_km=3000, peso_carga_kg=1000, pracas_pedagio=50),
    )

    # BITREM: (6,20 x 3000 + 340,00) x 0,90 = 17046,00 | pedágio: 7,40 x 7 eixos x 50 praças = 2590,00
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["frete_minimo"] == "17046.00"
    assert corpo["pedagio"] == "2590.00"
    assert corpo["valor_total"] == "19636.00"


def test_ct_028_distancia_acima_do_maximo_e_rejeitada(client, payload_cotacao, verificar_erro):
    resposta = client.post(COTACOES, json=payload_cotacao(distancia_km=3000.1, peso_carga_kg=1000))

    verificar_erro(resposta, 422, "distancia_km")


def test_ct_029_distancia_com_duas_casas_decimais_e_rejeitada(client, payload_cotacao, verificar_erro):
    resposta = client.post(COTACOES, json=payload_cotacao(distancia_km=10.25, peso_carga_kg=1000))

    verificar_erro(resposta, 422, "distancia_km")


def test_ct_088_distancia_com_uma_casa_decimal_e_aceita(client, payload_cotacao):
    resposta = client.post(COTACOES, json=payload_cotacao(distancia_km=100.5, peso_carga_kg=1000))

    assert resposta.status_code == 200
