import pytest

VIAGENS = "/api/v1/viagens"


# ---------------------------------------------------------------- RF05: alterar status

@pytest.mark.xfail(reason="DEF-17: respostas 404 não seguem o formato padrão {'erros': [...]} (usam 'detail')")
def test_ct_062_alterar_status_de_viagem_inexistente(client, verificar_erro):
    resposta = client.patch(f"{VIAGENS}/9999/status", json={"status": "EM_TRANSITO"})

    verificar_erro(resposta, 404)


def test_ct_117_corpo_sem_status_e_rejeitado(client, criar_viagem, verificar_erro):
    viagem = criar_viagem()

    resposta = client.patch(f"{VIAGENS}/{viagem['id']}/status", json={})

    verificar_erro(resposta, 422, "status")


# ---------------------------------------------------------------- RF06: rotas de apoio

def test_ct_063_health(client):
    resposta = client.get("/health")

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["status"] == "ok"
    assert corpo["versao"]


def test_ct_118_reset_apaga_todas_as_viagens(client, criar_viagem):
    viagem = criar_viagem()

    resposta = client.post("/api/v1/_teste/reset")

    assert resposta.status_code == 204
    assert client.get(VIAGENS).json()["total_itens"] == 0
    assert client.get(f"{VIAGENS}/{viagem['id']}").status_code == 404
