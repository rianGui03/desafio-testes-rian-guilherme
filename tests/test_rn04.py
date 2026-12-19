import pytest

VIAGENS = "/api/v1/viagens"
COTACOES = "/api/v1/cotacoes"

DEF04 = pytest.mark.xfail(reason="DEF-04: peso igual à carga máxima do tipo é rejeitado (usa >= em vez de >)")


@DEF04
def test_ct_021_peso_igual_a_carga_maxima_e_aceito(client, relogio_fixo, payload_viagem):
    resposta = client.post(VIAGENS, json=payload_viagem(tipo_veiculo="CARRETA", peso_carga_kg=33000))

    assert resposta.status_code == 201


def test_ct_022_peso_acima_da_carga_maxima_e_rejeitado(client, relogio_fixo, payload_viagem, verificar_erro):
    resposta = client.post(VIAGENS, json=payload_viagem(tipo_veiculo="CARRETA", peso_carga_kg=33001))

    verificar_erro(resposta, 422, "peso_carga_kg")


def test_ct_023_peso_zero_e_rejeitado(client, relogio_fixo, payload_viagem, verificar_erro):
    resposta = client.post(VIAGENS, json=payload_viagem(tipo_veiculo="CARRETA", peso_carga_kg=0))

    verificar_erro(resposta, 422, "peso_carga_kg")


def test_ct_024_tipo_de_veiculo_inexistente(client, relogio_fixo, payload_viagem, verificar_erro):
    resposta = client.post(VIAGENS, json=payload_viagem(tipo_veiculo="MOTO"))

    verificar_erro(resposta, 422, "tipo_veiculo")


# Valor-limite da carga máxima para os demais tipos (cotação): máximo é aceito, máximo + 1 é rejeitado
LIMITES_POR_TIPO = [
    pytest.param("VUC", 3000, 200, id="CT-079", marks=DEF04),
    pytest.param("VUC", 3001, 422, id="CT-080"),
    pytest.param("TOCO", 6000, 200, id="CT-081", marks=DEF04),
    pytest.param("TOCO", 6001, 422, id="CT-082"),
    pytest.param("TRUCK", 14000, 200, id="CT-083", marks=DEF04),
    pytest.param("TRUCK", 14001, 422, id="CT-084"),
    pytest.param("BITREM", 45000, 200, id="CT-085", marks=DEF04),
    pytest.param("BITREM", 45001, 422, id="CT-086"),
]


@pytest.mark.parametrize("tipo, peso, status_esperado", LIMITES_POR_TIPO)
def test_peso_limite_por_tipo(client, payload_cotacao, verificar_erro, tipo, peso, status_esperado):
    resposta = client.post(COTACOES, json=payload_cotacao(tipo_veiculo=tipo, peso_carga_kg=peso))

    if status_esperado == 200:
        assert resposta.status_code == 200
    else:
        verificar_erro(resposta, 422, "peso_carga_kg")
