import pytest

VIAGENS = "/api/v1/viagens"

# Tabela de decisão da RN10: a viagem nova conflita quando o MESMO motorista (CPF) já tem uma viagem
# ATIVA (AGENDADA ou EM_TRANSITO) na MESMA data de partida. Data padrão do payload: 2026-12-20.


def test_ct_051_conflito_com_viagem_agendada(client, relogio_fixo, payload_viagem, viagem_em_status, verificar_erro):
    viagem_em_status("AGENDADA")

    resposta = client.post(VIAGENS, json=payload_viagem())

    verificar_erro(resposta, 409)


@pytest.mark.xfail(reason="DEF-12: viagem EM_TRANSITO não bloqueia novo agendamento do motorista (só AGENDADA conta)")
def test_ct_052_conflito_com_viagem_em_transito(client, relogio_fixo, payload_viagem, viagem_em_status, verificar_erro):
    viagem_em_status("EM_TRANSITO")

    resposta = client.post(VIAGENS, json=payload_viagem())

    verificar_erro(resposta, 409)


def test_ct_053_viagem_cancelada_libera_a_data(client, relogio_fixo, payload_viagem, viagem_em_status):
    viagem_em_status("CANCELADA")

    resposta = client.post(VIAGENS, json=payload_viagem())

    assert resposta.status_code == 201


def test_ct_070_viagem_entregue_libera_a_data(client, relogio_fixo, payload_viagem, viagem_em_status):
    viagem_em_status("ENTREGUE")

    resposta = client.post(VIAGENS, json=payload_viagem())

    assert resposta.status_code == 201


def test_ct_071_mesmo_motorista_em_data_diferente_e_aceito(client, relogio_fixo, payload_viagem, viagem_em_status):
    viagem_em_status("AGENDADA", data_partida="2026-12-20")

    resposta = client.post(VIAGENS, json=payload_viagem(data_partida="2026-12-21"))

    assert resposta.status_code == 201


def test_ct_072_outro_motorista_na_mesma_data_e_aceito(client, relogio_fixo, payload_viagem, viagem_em_status):
    viagem_em_status("AGENDADA")

    resposta = client.post(VIAGENS, json=payload_viagem(motorista_cpf="111.444.777-35"))

    assert resposta.status_code == 201


def test_ct_073_motorista_e_identificado_pelo_cpf_sem_pontuacao(
    client, relogio_fixo, payload_viagem, viagem_em_status, verificar_erro
):
    viagem_em_status("AGENDADA", motorista_cpf="52998224725")

    resposta = client.post(VIAGENS, json=payload_viagem(motorista_cpf="529.982.247-25"))

    verificar_erro(resposta, 409)


def test_ct_074_validacoes_de_formato_vem_antes_do_conflito(
    client, relogio_fixo, payload_viagem, viagem_em_status, verificar_erro
):
    viagem_em_status("AGENDADA")

    # conflito de motorista E placa inválida: a RN10 só é avaliada depois de RN01 a RN08 e RN11
    resposta = client.post(VIAGENS, json=payload_viagem(placa="AB12345"))

    verificar_erro(resposta, 422, "placa")
