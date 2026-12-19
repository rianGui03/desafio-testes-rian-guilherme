from datetime import date, timedelta

import pytest

VIAGENS = "/api/v1/viagens"
HOJE = date(2026, 12, 18)  # data do relogio_fixo em Recife


def _criar_varias(criar_viagem, quantidade):
    """Cria N viagens do mesmo motorista em datas diferentes (nunca conflitam pela RN10)."""
    return [
        criar_viagem(data_partida=(HOJE + timedelta(days=i)).isoformat())
        for i in range(quantidade)
    ]


# ---------------------------------------------------------------- RF03: consultar viagem

@pytest.mark.xfail(reason="DEF-17: respostas 404 não seguem o formato padrão {'erros': [...]} (usam 'detail')")
def test_ct_058_viagem_inexistente_retorna_404_no_formato_padrao(client, verificar_erro):
    resposta = client.get(f"{VIAGENS}/9999")

    verificar_erro(resposta, 404)


def test_ct_106_consulta_devolve_a_viagem_criada(client, criar_viagem):
    criada = criar_viagem()

    resposta = client.get(f"{VIAGENS}/{criada['id']}")

    assert resposta.status_code == 200
    assert resposta.json() == criada


# ---------------------------------------------------------------- RF04: listar viagens

@pytest.mark.xfail(reason="DEF-15: o filtro por placa não é normalizado como na RN01 (maiúsculas e hífen)")
def test_ct_059_filtro_por_placa_e_normalizado(client, criar_viagem):
    criar_viagem(placa="ABC-1234", data_partida="2026-12-20")
    criar_viagem(placa="ABC1D23", data_partida="2026-12-21")

    resposta = client.get(VIAGENS, params={"placa": "abc-1234"})

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["total_itens"] == 1
    assert corpo["itens"][0]["placa"] == "ABC1234"


@pytest.mark.xfail(reason="DEF-14: total_paginas usa divisão inteira (arredonda para baixo) em vez de arredondar para cima")
def test_ct_060_total_de_paginas_de_23_itens(client, criar_viagem):
    _criar_varias(criar_viagem, 23)

    corpo = client.get(VIAGENS, params={"pagina": 1, "tamanho": 10}).json()

    assert corpo["total_itens"] == 23
    assert corpo["total_paginas"] == 3


def test_ct_061_sem_viagens(client):
    resposta = client.get(VIAGENS)

    assert resposta.status_code == 200
    assert resposta.json() == {"itens": [], "pagina": 1, "tamanho": 10, "total_itens": 0, "total_paginas": 0}


def test_ct_107_primeira_e_ultima_pagina_de_23_itens(client, criar_viagem):
    _criar_varias(criar_viagem, 23)

    primeira = client.get(VIAGENS, params={"pagina": 1, "tamanho": 10}).json()
    ultima = client.get(VIAGENS, params={"pagina": 3, "tamanho": 10}).json()

    assert len(primeira["itens"]) == 10
    assert len(ultima["itens"]) == 3
    assert (primeira["pagina"], primeira["tamanho"], primeira["total_itens"]) == (1, 10, 23)


def test_ct_108_dez_itens_cabem_em_uma_pagina(client, criar_viagem):
    _criar_varias(criar_viagem, 10)

    corpo = client.get(VIAGENS, params={"tamanho": 10}).json()

    assert corpo["total_itens"] == 10
    assert corpo["total_paginas"] == 1


@pytest.mark.xfail(reason="DEF-14: total_paginas usa divisão inteira (arredonda para baixo) em vez de arredondar para cima")
def test_ct_109_onze_itens_precisam_de_duas_paginas(client, criar_viagem):
    _criar_varias(criar_viagem, 11)

    corpo = client.get(VIAGENS, params={"tamanho": 10}).json()

    assert corpo["total_itens"] == 11
    assert corpo["total_paginas"] == 2


def test_ct_110_ordenacao_por_data_e_depois_por_id(client, criar_viagem):
    a = criar_viagem(data_partida="2026-12-22")
    b = criar_viagem(data_partida="2026-12-21")
    c = criar_viagem(data_partida="2026-12-21", motorista_cpf="111.444.777-35")

    ids = [v["id"] for v in client.get(VIAGENS).json()["itens"]]

    # data crescente; em caso de empate (b e c), id crescente
    assert ids == [b["id"], c["id"], a["id"]]


def test_ct_111_filtro_por_status(client, criar_viagem):
    a = criar_viagem(data_partida="2026-12-20")
    b = criar_viagem(data_partida="2026-12-21")
    client.patch(f"{VIAGENS}/{b['id']}/status", json={"status": "CANCELADA"})

    canceladas = client.get(VIAGENS, params={"status": "CANCELADA"}).json()
    agendadas = client.get(VIAGENS, params={"status": "AGENDADA"}).json()

    assert [v["id"] for v in canceladas["itens"]] == [b["id"]]
    assert [v["id"] for v in agendadas["itens"]] == [a["id"]]


def test_ct_112_status_invalido_no_filtro(client, verificar_erro):
    resposta = client.get(VIAGENS, params={"status": "INEXISTENTE"})

    verificar_erro(resposta, 422, "status")


@pytest.mark.parametrize(
    "parametros, campo",
    [
        pytest.param({"pagina": 0}, "pagina", id="CT-113"),
        pytest.param({"tamanho": 0}, "tamanho", id="CT-114"),
        pytest.param({"tamanho": 51}, "tamanho", id="CT-115"),
    ],
)
def test_parametros_de_paginacao_fora_da_faixa(client, verificar_erro, parametros, campo):
    resposta = client.get(VIAGENS, params=parametros)

    verificar_erro(resposta, 422, campo)


def test_ct_116_tamanho_maximo_de_pagina_e_aceito(client):
    resposta = client.get(VIAGENS, params={"tamanho": 50})

    assert resposta.status_code == 200
    assert resposta.json()["tamanho"] == 50
