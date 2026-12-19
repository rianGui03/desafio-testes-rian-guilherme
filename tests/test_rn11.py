import pytest

VIAGENS = "/api/v1/viagens"
COTACOES = "/api/v1/cotacoes"

# Tabela de decisão da RN11
# | carga perigosa | motorista com MOPP | resultado |
# | sim            | sim                | 201       |
# | sim            | não                | 422       |
# | sim            | não informado      | 422 (padrão do MOPP é false) |
# | não            | sim                | 201       |
# | não            | não                | 201       |


def test_ct_054_perigosa_sem_mopp_e_rejeitada(client, relogio_fixo, payload_viagem, verificar_erro):
    resposta = client.post(VIAGENS, json=payload_viagem(carga_perigosa=True, motorista_mopp=False))

    # Premissa LAC-04: o erro aponta motorista_mopp
    verificar_erro(resposta, 422, "motorista_mopp")


def test_ct_055_perigosa_com_mopp_e_aceita(client, relogio_fixo, payload_viagem):
    resposta = client.post(VIAGENS, json=payload_viagem(carga_perigosa=True, motorista_mopp=True))

    assert resposta.status_code == 201
    assert resposta.json()["status"] == "AGENDADA"


@pytest.mark.xfail(reason="DEF-13: carga perigosa sem informar motorista_mopp é aceita (o padrão deveria ser false)")
def test_ct_075_perigosa_com_mopp_omitido_e_rejeitada(client, relogio_fixo, payload_viagem, verificar_erro):
    payload = payload_viagem(carga_perigosa=True)
    del payload["motorista_mopp"]

    resposta = client.post(VIAGENS, json=payload)

    verificar_erro(resposta, 422, "motorista_mopp")


def test_ct_076_nao_perigosa_sem_mopp_e_aceita(client, relogio_fixo, payload_viagem):
    resposta = client.post(VIAGENS, json=payload_viagem(carga_perigosa=False, motorista_mopp=False))

    assert resposta.status_code == 201


def test_ct_077_nao_perigosa_com_mopp_e_aceita(client, relogio_fixo, payload_viagem):
    resposta = client.post(VIAGENS, json=payload_viagem(carga_perigosa=False, motorista_mopp=True))

    assert resposta.status_code == 201


def test_ct_078_cotacao_de_carga_perigosa_nao_exige_mopp(client, payload_cotacao):
    resposta = client.post(COTACOES, json=payload_cotacao(carga_perigosa=True))

    assert resposta.status_code == 200
    assert resposta.json()["carga_perigosa"] is True
