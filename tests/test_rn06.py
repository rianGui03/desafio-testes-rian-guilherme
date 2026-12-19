import pytest

COTACOES = "/api/v1/cotacoes"


def _cotar(client, payload_cotacao, **campos):
    resposta = client.post(COTACOES, json=payload_cotacao(**campos))
    assert resposta.status_code == 200, resposta.text
    return resposta.json()


# Tabela de decisão da RN06 (TRUCK: 3,50/km e 180,00 de carga e descarga)
# | carga perigosa | distância >= 1000 km | frete                                  |
# | não            | não                  | 3,50 x d + 180                         |
# | não            | sim                  | (3,50 x d + 180) x 0,90                |
# | sim            | não                  | 3,50 x d x 1,20 + 180                  |
# | sim            | sim                  | (3,50 x d x 1,20 + 180) x 0,90         |


def test_ct_030_sem_perigosa_abaixo_de_1000_km(client, payload_cotacao):
    corpo = _cotar(client, payload_cotacao, distancia_km=999.9, peso_carga_kg=1000, carga_perigosa=False)

    # 3,50 x 999,9 + 180 = 3679,65 (sem desconto)
    assert corpo["frete_minimo"] == "3679.65"
    assert corpo["pedagio"] == "0.00"
    assert corpo["valor_total"] == "3679.65"


@pytest.mark.xfail(reason="DEF-06: viagem de exatamente 1000 km não recebe o desconto de 10% (usa > em vez de >=)")
def test_ct_031_sem_perigosa_em_1000_km_recebe_desconto(client, payload_cotacao):
    corpo = _cotar(client, payload_cotacao, distancia_km=1000, peso_carga_kg=1000, carga_perigosa=False)

    # (3,50 x 1000 + 180) x 0,90 = 3312,00 (premissa AMB-01: "a partir de" inclui 1000 km)
    assert corpo["frete_minimo"] == "3312.00"
    assert corpo["valor_total"] == "3312.00"


@pytest.mark.xfail(reason="DEF-05: o adicional de 20% da carga perigosa incide também sobre a carga e descarga")
def test_ct_032_perigosa_abaixo_de_1000_km(client, payload_cotacao):
    corpo = _cotar(client, payload_cotacao, distancia_km=500, peso_carga_kg=1000, carga_perigosa=True)

    # 3,50 x 500 x 1,20 + 180 = 2280,00 (o adicional incide só sobre o componente de distância)
    assert corpo["frete_minimo"] == "2280.00"
    assert corpo["valor_total"] == "2280.00"


@pytest.mark.xfail(reason="DEF-05: o adicional de 20% da carga perigosa incide também sobre a carga e descarga")
def test_ct_033_perigosa_acima_de_1000_km_com_pedagio(client, payload_cotacao):
    corpo = _cotar(
        client,
        payload_cotacao,
        tipo_veiculo="CARRETA",
        distancia_km=1200,
        peso_carga_kg=20000,
        carga_perigosa=True,
        pracas_pedagio=5,
    )

    # (4,90 x 1200 x 1,20 + 260) x 0,90 = 6584,40 | pedágio: 7,40 x 5 eixos x 5 praças = 185,00
    assert corpo["frete_minimo"] == "6584.40"
    assert corpo["pedagio"] == "185.00"
    assert corpo["valor_total"] == "6769.40"


@pytest.mark.xfail(reason="DEF-08: o frete é calculado com float e round(): 1976,175 vira 1976,17 em vez de 1976,18 (meio para cima)")
def test_ct_089_arredondamento_meio_para_cima(client, payload_cotacao):
    corpo = _cotar(client, payload_cotacao, tipo_veiculo="VUC", distancia_km=1007.5, peso_carga_kg=1000)

    # (2,10 x 1007,5 + 80,00) x 0,90 = 1976,175 -> meio para cima: 1976,18
    assert corpo["frete_minimo"] == "1976.18"
    assert corpo["valor_total"] == "1976.18"
