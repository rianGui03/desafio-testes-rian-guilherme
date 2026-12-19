import pytest

VIAGENS = "/api/v1/viagens"

DEF11 = pytest.mark.xfail(reason="DEF-11: viagem EM_TRANSITO pode ser cancelada (RN09: só AGENDADA cancela)")

# Teste de transição de estados: as 16 combinações (4 status de origem x 4 status de destino).
# (origem, destino, status esperado). 200 = transição permitida; 409 = não permitida.
TRANSICOES = [
    pytest.param("AGENDADA", "EM_TRANSITO", 200, id="CT-040"),
    pytest.param("AGENDADA", "CANCELADA", 200, id="CT-041"),
    pytest.param("AGENDADA", "AGENDADA", 409, id="CT-042"),
    pytest.param("AGENDADA", "ENTREGUE", 409, id="CT-043"),
    pytest.param("EM_TRANSITO", "ENTREGUE", 200, id="CT-044"),
    pytest.param("EM_TRANSITO", "CANCELADA", 409, id="CT-045", marks=DEF11),
    pytest.param("EM_TRANSITO", "EM_TRANSITO", 409, id="CT-046"),
    pytest.param("EM_TRANSITO", "AGENDADA", 409, id="CT-047"),
    pytest.param("ENTREGUE", "EM_TRANSITO", 409, id="CT-048"),
    pytest.param("CANCELADA", "AGENDADA", 409, id="CT-049"),
    pytest.param("ENTREGUE", "AGENDADA", 409, id="CT-064"),
    pytest.param("ENTREGUE", "ENTREGUE", 409, id="CT-065"),
    pytest.param("ENTREGUE", "CANCELADA", 409, id="CT-066"),
    pytest.param("CANCELADA", "EM_TRANSITO", 409, id="CT-067"),
    pytest.param("CANCELADA", "ENTREGUE", 409, id="CT-068"),
    pytest.param("CANCELADA", "CANCELADA", 409, id="CT-069"),
]


@pytest.mark.parametrize("origem, destino, status_esperado", TRANSICOES)
def test_transicao_de_status(client, viagem_em_status, verificar_erro, origem, destino, status_esperado):
    viagem_id = viagem_em_status(origem)

    resposta = client.patch(f"{VIAGENS}/{viagem_id}/status", json={"status": destino})

    if status_esperado == 200:
        assert resposta.status_code == 200
        assert resposta.json()["status"] == destino
    else:
        verificar_erro(resposta, 409, "status")
        # a viagem permanece no status anterior
        assert client.get(f"{VIAGENS}/{viagem_id}").json()["status"] == origem


@pytest.mark.xfail(reason="DEF-16: status inexistente no PATCH causa erro 500 (KeyError) em vez de 422")
def test_ct_050_status_inexistente_retorna_422(client_tolerante, relogio_fixo, payload_viagem, verificar_erro):
    viagem = client_tolerante.post(VIAGENS, json=payload_viagem()).json()

    resposta = client_tolerante.patch(f"{VIAGENS}/{viagem['id']}/status", json={"status": "INEXISTENTE"})

    verificar_erro(resposta, 422, "status")
