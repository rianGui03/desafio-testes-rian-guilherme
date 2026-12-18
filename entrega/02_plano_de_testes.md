# Plano de testes — RotaCerta v1.3

## 1. Objetivo e escopo

Avaliar se a v1.3 cumpre a especificação (RF01-RF06, RN-01-RN-11) e recomendar a liberação ou não.

### 1.1 Dentro do escopo

- Cotação de frete e pedágio (RF01, RN04–RN07)
- Agendamento e validações de entrada (RF02, RN01–RN03, RN08, RN11)
- Consulta, listagem e paginação (RF03, RF04)
- Ciclo de vida e conflito de motorista (RF05, RN09, RN10)
- Formato padrão de erro (seção 2 e 5)

### 1.2 Fora do escopo (e por quê)

- Desempenho e carga: a especificação não define metas e o tempo é de 10 h
- Segurança e autenticação: não há requisitos na especificação
- Persistência e concorrência: dados ficam em memória, sem requisito
- Interface gráfica: o sistema é só API

## 2. Análise de riscos

Os riscos são analisados com base na complexidade da regra e da leitura dos módulos contidos em app/. Os pontos de atenção são hipóteses a serem confirmadas com testes, não defeitos confirmados.
| # | Risco | Prob. | Impacto | Prioridade | Pontos de atenção (código) | Como será tratado |
|---|---|---|---|---|---|---|
| R1 | Cálculo incorreto de frete e pedágio (RN04, RN06, RN07) | Alta | Alto (valor financeiro) | 1 | Cálculo com `float` e `round`; vários passos encadeados (adicional, desconto, arredondamento); constantes de eixos duplicadas em `config.py` | Tabela de decisão e valor-limite; os 5 tipos de veículo; esperados calculados à mão com `Decimal` |
| R2 | Ciclo de vida e disponibilidade do motorista (RN09, RN10) | Alta | Alto | 1 | Transições e "status ativos" definidos à mão em `regras.py` | Teste de transição de estados com as 16 combinações (4×4); cenários de conflito com viagem ativa, cancelada e entregue |
| R3 | Validação de CPF e placa (RN01, RN02) | Alta | Médio–alto | 2 | Dígito verificador implementado à mão; normalização da placa em módulo próprio | Partição de equivalência e valor-limite: CPFs válidos (inclusive com dígito 0), inválidos e repetidos; placas nos dois formatos, com hífen e em minúsculas |
| R4 | Janela de datas e fuso (RN08) | Média | Alto | 2 | "Hoje" derivado de `relogio.agora_utc()`, e o fuso de referência é America/Recife | Valor-limite (ontem, hoje, +89, +90, +91 dias) com relógio fixo, incluindo instantes perto da virada de dia em Recife |
| R5 | Tratamento de erros e formato padrão (seções 2 e 5) | Média | Médio–alto | 2 | Erros vêm de caminhos diferentes (handler do FastAPI, `HTTPException`, respostas montadas à mão); entradas fora do enum no PATCH | Verificar estrutura `{"erros": [{"campo", "mensagem"}]}` em todo 404/409/422 e que nenhuma entrada inválida gera 500 |
| R6 | Listagem, filtros e paginação (RF04) | Média | Médio | 3 | Cálculo de `total_paginas` e filtro por placa | Valor-limite (0, 1, múltiplo e não múltiplo do tamanho); filtros com placa em formatos diferentes; ordenação com empate |
| R7 | Validações de campos simples (nome, origem, destino, peso, distância, praças) | Baixa–média | Médio | 4 | Regras diretas, mas com muitos limites | Valor-limite nos extremos (RN04, RN05, 0 a 50 praças, 1 e 100 caracteres) |
| R8 | Rotas de apoio (`/health`, reset) | Baixa | Baixo | 5 | — | Um teste por rota; o reset é usado pela fixture |

## 3. Abordagem

- **Níveis e tipos:**
- **Técnicas de projeto:**
  - partição de equivalência (RN01, RN02, RN04);
  - análise de valor-limite (RN04, RN05, RN08, RF04);
  - tabela de decisão (RN06: carga perigosa × distância; RN11: carga perigosa x MOPP);
  - transição de estados (RN09)
- **Oráculo:** sempre a especificação, com esperados calculados à mão. Nunca a resposta atual da API.
- **Defeitos:** teste que falha por defeito é marcado com `xfail(reason="DEF-NN: ...")`, e o relatório correspondente é escrito só depois de reproduzir.
- **Manual × automatizado:** a maior parte é automatizada. A exploração manual (`/docs`) serve para investigar comportamentos suspeitos antes de escrever o teste.
- **Priorização:** profundidade em R1 e R2, depois R3, R4 e R5. R6 a R8 recebem cobertura menor.

## 4. Ambiente e dados de teste

- Python 3.11 ou superior, ambiente virtual, dependências de `requirements.txt`.
- Execução com `pytest` na raiz, sem servidor.
- Isolamento: fixture `client` que limpa o repositório antes e depois de cada teste.
- Data e hora: relógio fixo com `monkeypatch` em `app.relogio.agora_utc`, para que nenhum teste dependa do dia da execução.
- Dados fictícios: CPFs válidos gerados pelo algoritmo, placas no formato antigo e Mercosul, datas relativas ao relógio fixo. Nenhum dado pessoal real.
- Os IDs das viagens vêm da resposta do POST, sem depender de valor absoluto (premissa LAC-03).

## 5. Critérios de entrada, de saída e de suspensão

- **Entrada:** pacote original commitado e enviado; ambiente instalado; `pytest` inicial com os 3 testes passando.
- **Saída:**
  - R1 e R2 com cobertura de todas as regras associadas e valores-limite;
  - R3, R4 e R5 com ao menos um caso por regra;
  - `pytest` sem falhas e sem erros, aceitando apenas `xfailed`;
  - cobertura de linhas de `app/` de pelo menos 90% (meta, a ajustar depois da primeira medição com `pytest-cov`);
  - todos os defeitos reproduzidos têm relatório e teste `xfail`;
  - estrutura final do repositório conferida com a seção 6.3 do enunciado.
- **Suspensão:** a API não carrega ou o `pytest` quebra por problema de ambiente ou de dependência.

## 6. Cronograma (dentro das 10 horas) e métricas de acompanhamento

| Atividade                                | Tempo estimado |
| ---------------------------------------- | -------------- |
| T1 Análise da especificação              | 1 h            |
| T2 Plano de testes                       | 0,5 h          |
| T3 Casos de teste                        | 1,5 h          |
| T4 Automação e T5 defeitos (em paralelo) | 4 h            |
| T6 Revisão dos testes gerados por IA     | 0,75 h         |
| T7 Pipeline e README                     | 0,5 h          |
| T8 Relatório final e uso de IA           | 0,5 h          |
| Revisão final, `pytest`, tag e entrega   | 0,75 h         |

**Métricas:**

- Regras (RF e RN) com pelo menos um caso planejado e um automatizado.
- Casos automatizados × casos planejados.
- Defeitos por severidade e por regra.
- Cobertura de linhas de `app/` (`pytest --cov=app`).
- Testes `xfailed` × testes aprovados.
