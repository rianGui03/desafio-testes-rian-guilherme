import pytest

VIAGENS = "/api/v1/viagens"


def test_ct_006_cpf_valido_sem_pontuacao_normalizado(client, relogio_fixo, payload_viagem):
    resposta = client.post(VIAGENS, json=payload_viagem(motorista_cpf="52998224725"))

    assert resposta.status_code == 201
    assert resposta.json()["motorista_cpf"] == "52998224725"


def test_ct_007_cpf_valido_com_pontuacao_normalizado(client, relogio_fixo, payload_viagem):
    resposta = client.post(VIAGENS, json=payload_viagem(motorista_cpf="529.982.247-25"))

    assert resposta.status_code == 201
    assert resposta.json()["motorista_cpf"] == "52998224725"


def test_ct_008_cpf_digitos_verificadores_invalidos(client, relogio_fixo, payload_viagem, verificar_erro):
    resposta = client.post(VIAGENS, json=payload_viagem(motorista_cpf="529.982.247-24"))

    verificar_erro(resposta, 422, "motorista_cpf")


@pytest.mark.xfail(reason="DEF-02: cpf_valido aceita CPF com os 11 dígitos iguais (111.111.111-11)")
def test_ct_009_cpf_digitos_repetidos(client, relogio_fixo, payload_viagem, verificar_erro):
    resposta = client.post(VIAGENS, json=payload_viagem(motorista_cpf="111.111.111-11"))

    verificar_erro(resposta, 422, "motorista_cpf")


def test_ct_010_cpf_vazio(client, relogio_fixo, payload_viagem, verificar_erro):
    resposta = client.post(VIAGENS, json=payload_viagem(motorista_cpf=""))

    verificar_erro(resposta, 422, "motorista_cpf")


def test_ct_011_cpf_tamanho_invalido(client, relogio_fixo, payload_viagem, verificar_erro):
    resposta = client.post(VIAGENS, json=payload_viagem(motorista_cpf="1234567890"))

    verificar_erro(resposta, 422, "motorista_cpf")


@pytest.mark.xfail(reason="DEF-03: cpf_valido rejeita CPF válido cujo dígito verificador é 0 (resto 10)")
def test_ct_119_cpf_valido_com_primeiro_digito_verificador_zero(client, relogio_fixo, payload_viagem):
    # 123.456.789-09: pelo algoritmo da Receita, o 1º dígito verificador é 0 (resto 10)
    resposta = client.post(VIAGENS, json=payload_viagem(motorista_cpf="123.456.789-09"))

    assert resposta.status_code == 201
    assert resposta.json()["motorista_cpf"] == "12345678909"


@pytest.mark.xfail(reason="DEF-03: cpf_valido rejeita CPF válido cujo dígito verificador é 0 (resto 10)")
def test_ct_120_cpf_valido_com_segundo_digito_verificador_zero(client, relogio_fixo, payload_viagem):
    # 100.000.028-10: pelo algoritmo da Receita, o 2º dígito verificador é 0 (resto 10)
    resposta = client.post(VIAGENS, json=payload_viagem(motorista_cpf="100.000.028-10"))

    assert resposta.status_code == 201
    assert resposta.json()["motorista_cpf"] == "10000002810"
