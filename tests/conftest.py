from datetime import datetime, timezone
import pytest
from fastapi.testclient import TestClient

from app import relogio, repositorio
from app.main import app


@pytest.fixture
def client():
    """Cliente HTTP em processo, com o repositório vazio a cada teste."""
    repositorio.limpar()
    with TestClient(app) as c:
        yield c
    repositorio.limpar()


@pytest.fixture
def client_tolerante():
    """Cliente que devolve a resposta 500 em vez de levantar a exceção do servidor.

    Usado nos testes que verificam que uma entrada inválida nunca derruba a API.
    """
    repositorio.limpar()
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c
    repositorio.limpar()


@pytest.fixture
def relogio_fixo(monkeypatch):
    """Fixa o instante atual em UTC para testes determinísticos de data (RN08)."""
    instante_fixo = datetime(2026, 12, 18, 15, 0, 0, tzinfo=timezone.utc)
    monkeypatch.setattr(relogio, "agora_utc", lambda: instante_fixo)
    return instante_fixo


@pytest.fixture
def fixar_relogio(monkeypatch):
    """Devolve uma função que fixa qualquer instante UTC (para testes de virada de dia e fuso)."""

    def _fixar(instante):
        monkeypatch.setattr(relogio, "agora_utc", lambda: instante)

    return _fixar


@pytest.fixture
def payload_viagem():
    """Retorna uma função fábrica para criar payloads válidos de viagem com ajustes pontuais."""

    def _montar(**sobrescritas):
        base = {
            "tipo_veiculo": "TRUCK",
            "distancia_km": 100,
            "peso_carga_kg": 5000,
            "carga_perigosa": False,
            "pracas_pedagio": 0,
            "placa": "ABC1D23",
            "motorista_nome": "Pedro Silva",
            "motorista_cpf": "52998224725",
            "motorista_mopp": False,
            "origem": "Recife",
            "destino": "Salvador",
            "data_partida": "2026-12-20",
        }
        base.update(sobrescritas)
        return base

    return _montar


@pytest.fixture
def payload_cotacao():
    """Fábrica de payloads válidos de cotação (RF01) com ajustes pontuais."""

    def _montar(**sobrescritas):
        base = {"tipo_veiculo": "TRUCK", "distancia_km": 100, "peso_carga_kg": 5000}
        base.update(sobrescritas)
        return base

    return _montar


@pytest.fixture
def verificar_erro():
    """Confere o formato padrão de erro (seção 2) e, opcionalmente, o campo apontado."""

    def _verificar(resposta, status, campo=None):
        assert resposta.status_code == status
        corpo = resposta.json()
        assert isinstance(corpo.get("erros"), list) and corpo["erros"]
        for erro in corpo["erros"]:
            assert isinstance(erro.get("campo"), str)
            assert isinstance(erro.get("mensagem"), str)
        if campo is not None:
            assert any(e["campo"] == campo for e in corpo["erros"])

    return _verificar


@pytest.fixture
def criar_viagem(client, relogio_fixo, payload_viagem):
    """Cria uma viagem válida (espera 201) e devolve o JSON da resposta."""

    def _criar(**sobrescritas):
        resposta = client.post("/api/v1/viagens", json=payload_viagem(**sobrescritas))
        assert resposta.status_code == 201, resposta.text
        return resposta.json()

    return _criar


@pytest.fixture
def viagem_em_status(client, criar_viagem):
    """Cria uma viagem e a leva ao status pedido usando só transições válidas. Devolve o id."""
    caminhos = {
        "AGENDADA": [],
        "EM_TRANSITO": ["EM_TRANSITO"],
        "ENTREGUE": ["EM_TRANSITO", "ENTREGUE"],
        "CANCELADA": ["CANCELADA"],
    }

    def _preparar(status, **sobrescritas):
        viagem = criar_viagem(**sobrescritas)
        for passo in caminhos[status]:
            r = client.patch(f"/api/v1/viagens/{viagem['id']}/status", json={"status": passo})
            assert r.status_code == 200, r.text
        return viagem["id"]

    return _preparar