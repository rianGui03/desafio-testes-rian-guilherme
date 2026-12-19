# RotaCerta API — Suíte de Testes

## Sobre

Este repositório contém a suíte de testes automatizados da API RotaCerta, desenvolvida com **pytest** e **FastAPI TestClient**.

Os testes verificam os requisitos funcionais e as regras de negócio especificadas para a versão 1.3 da API.

## Pré-requisitos

- Python 3.12 ou superior.
- Git.
- Acesso ao terminal.

## Instalação

Clone o repositório e acesse sua pasta:

```bash
git clone URL_DO_REPOSITORIO
cd NOME_DO_REPOSITORIO
```

Crie e ative um ambiente virtual.

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux/macOS:**

```bash
python -m venv .venv
source .venv/bin/activate
```

Instale as dependências:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Executando os testes

Para executar toda a suíte:

```bash
pytest -v
```

Para executar um arquivo específico:

```bash
pytest -v tests/test_ia_revisado.py
```

## Relatório de cobertura

Para executar os testes e gerar o relatório de cobertura do pacote `app`:

```bash
pytest -v --cov=app --cov-report=term-missing --cov-report=xml:coverage.xml --junitxml=junit.xml
```

O comando apresenta a cobertura no terminal e gera:

- `coverage.xml`: relatório de cobertura.
- `junit.xml`: resultados dos testes no formato JUnit.

## Interpretando os resultados

- **PASSED:** teste executado e aprovado.
- **FAILED:** teste apresentou uma falha inesperada.
- **XFAIL:** falha esperada, associada a um defeito conhecido e documentado.
- **XPASS:** teste marcado como falha esperada passou inesperadamente. Com `xfail_strict = true`, isso é tratado como falha.

## Integração contínua

O projeto utiliza **GitHub Actions** para executar automaticamente a suíte de testes a cada `push`.

O workflow está localizado em:

```text
.github/workflows/testes.yml
```

Ele instala as dependências, executa os testes com cobertura do pacote `app` e publica os relatórios como artefatos da execução.

Os resultados podem ser consultados na aba **Actions** do repositório no GitHub.
