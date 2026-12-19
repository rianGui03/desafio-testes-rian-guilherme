# Relatório de Defeitos — RotaCerta API v1.3.0

**Versão avaliada:** 1.3.0  
**Suíte executada:** `pytest -v`  
**Resultado:** 99 passed, 26 xfailed  
**Total de defeitos identificados:** 17

---

## DEF-01 — Placas em letras minúsculas não são normalizadas

| Campo             | Valor                                                         |
| ----------------- | ------------------------------------------------------------- |
| Regra violada     | RN01                                                          |
| Severidade        | Média                                                         |
| Prioridade        | Média                                                         |
| Versão            | 1.3.0                                                         |
| Teste que detecta | `tests/test_rn01.py::test_ct_003_placa_minuscula_normalizada` |

**Pré-condições**

API disponível e dados de viagem válidos, exceto pela placa enviada em letras minúsculas.

**Passos para reproduzir**

```bash
pytest -v tests/test_rn01.py::test_ct_003_placa_minuscula_normalizada
```

**Resultado esperado**

A RN01 determina que a placa seja normalizada para letras maiúsculas antes da validação e do armazenamento. Uma placa como `abc1d23` deve ser aceita e armazenada como `ABC1D23`.

**Resultado obtido**

O teste foi marcado como `XFAIL`, indicando que a implementação atual não atende ao comportamento esperado.

**Evidência**

Execução do pytest:

```text
XFAIL tests/test_rn01.py::test_ct_003_placa_minuscula_normalizada
```

**Justificativa da severidade e da prioridade**

Severidade média porque placas válidas podem ser rejeitadas dependendo da forma como são digitadas. Prioridade média porque prejudica a entrada de dados, mas existe uma alternativa manual: informar a placa em letras maiúsculas.

**Causa provável**

Em `app/validacoes.py`, a função `normalizar_placa()` remove espaços e hífens, mas não converte a placa para maiúsculas.

---

## DEF-02 — CPF com todos os dígitos iguais é aceito

| Campo             | Valor                                                   |
| ----------------- | ------------------------------------------------------- |
| Regra violada     | RN02                                                    |
| Severidade        | Alta                                                    |
| Prioridade        | Alta                                                    |
| Versão            | 1.3.0                                                   |
| Teste que detecta | `tests/test_rn02.py::test_ct_009_cpf_digitos_repetidos` |

**Pré-condições**

API disponível para receber uma solicitação de criação de viagem.

**Passos para reproduzir**

```bash
pytest -v tests/test_rn02.py::test_ct_009_cpf_digitos_repetidos
```

**Resultado esperado**

A RN02 determina que CPFs com os 11 dígitos iguais sejam considerados inválidos, mesmo quando a verificação matemática dos dígitos pudesse indicar uma combinação aparentemente válida.

Exemplo: `111.111.111-11` deve ser rejeitado com HTTP 422.

**Resultado obtido**

O teste foi marcado como `XFAIL`. A implementação aceita um CPF composto por 11 dígitos iguais.

**Evidência**

```text
XFAIL tests/test_rn02.py::test_ct_009_cpf_digitos_repetidos
```

**Justificativa da severidade e da prioridade**

Severidade alta porque permite o cadastro de viagens com um documento inválido, comprometendo a confiabilidade da identificação do motorista. Prioridade alta porque a validação de CPF é uma regra fundamental do agendamento.

**Causa provável**

Em `app/validacoes.py`, a função `cpf_valido()` verifica o tamanho e os dígitos verificadores, mas não verifica se todos os dígitos são iguais.

---

## DEF-03 — CPFs válidos com dígito verificador zero são rejeitados

| Campo             | Valor                                                                                                                                                                |
| ----------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Regra violada     | RN02                                                                                                                                                                 |
| Severidade        | Alta                                                                                                                                                                 |
| Prioridade        | Alta                                                                                                                                                                 |
| Versão            | 1.3.0                                                                                                                                                                |
| Teste que detecta | `tests/test_rn02.py::test_ct_119_cpf_valido_com_primeiro_digito_verificador_zero` e `tests/test_rn02.py::test_ct_120_cpf_valido_com_segundo_digito_verificador_zero` |

**Pré-condições**

API disponível para validar CPFs durante a criação de viagens.

**Passos para reproduzir**

```bash
pytest -v tests/test_rn02.py::test_ct_119_cpf_valido_com_primeiro_digito_verificador_zero tests/test_rn02.py::test_ct_120_cpf_valido_com_segundo_digito_verificador_zero
```

**Resultado esperado**

A RN02 exige que a validação dos dígitos verificadores siga o algoritmo oficial do CPF. CPFs válidos cujo dígito verificador calculado seja zero devem ser aceitos.

Os casos CT-119 e CT-120 verificam as duas posições possíveis de dígito verificador zero.

**Resultado obtido**

Ambos os testes foram marcados como `XFAIL`. A implementação rejeita os CPFs válidos utilizados nesses casos.

**Evidência**

```text
XFAIL tests/test_rn02.py::test_ct_119_cpf_valido_com_primeiro_digito_verificador_zero
XFAIL tests/test_rn02.py::test_ct_120_cpf_valido_com_segundo_digito_verificador_zero
```

**Justificativa da severidade e da prioridade**

Severidade alta porque impede o cadastro de motoristas que possuem CPFs válidos. Prioridade alta porque a validação incorreta pode bloquear usuários legítimos e comprometer o funcionamento do agendamento.

**Causa provável**

Em `app/validacoes.py`, a função `_digito()` calcula `(soma * 10) % 11`, mas não converte o resultado 10 para 0, conforme exige o algoritmo do CPF.

---

## DEF-04 — Peso igual à capacidade máxima do veículo é rejeitado

| Campo             | Valor                                                                                                                  |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------- |
| Regra violada     | RN04                                                                                                                   |
| Severidade        | Alta                                                                                                                   |
| Prioridade        | Alta                                                                                                                   |
| Versão            | 1.3.0                                                                                                                  |
| Teste que detecta | `tests/test_rn04.py::test_ct_021_peso_igual_a_carga_maxima_e_aceito` e `tests/test_rn04.py::test_peso_limite_por_tipo` |

**Pré-condições**

API disponível para cotação ou criação de viagem. O peso informado deve ser exatamente igual à capacidade máxima do veículo.

**Passos para reproduzir**

```bash
pytest -v tests/test_rn04.py::test_ct_021_peso_igual_a_carga_maxima_e_aceito tests/test_rn04.py::test_peso_limite_por_tipo
```

**Resultado esperado**

A RN04 estabelece limites máximos inclusivos para cada tipo de veículo. Portanto, o peso exatamente igual à capacidade máxima deve ser aceito.

Exemplos:

- VUC: 3.000 kg;
- TOCO: 6.000 kg;
- TRUCK: 14.000 kg;
- CARRETA: 33.000 kg;
- BITREM: 45.000 kg.

**Resultado obtido**

Os testes de peso exatamente igual ao limite foram marcados como `XFAIL`. Os testes de peso acima do limite foram aprovados, indicando que a rejeição de valores acima da capacidade funciona, mas a igualdade não.

**Evidência**

```text
XFAIL tests/test_rn04.py::test_ct_021_peso_igual_a_carga_maxima_e_aceito
XFAIL tests/test_rn04.py::test_peso_limite_por_tipo[CT-079]
XFAIL tests/test_rn04.py::test_peso_limite_por_tipo[CT-081]
XFAIL tests/test_rn04.py::test_peso_limite_por_tipo[CT-083]
XFAIL tests/test_rn04.py::test_peso_limite_por_tipo[CT-085]
```

**Justificativa da severidade e da prioridade**

Severidade alta porque rejeita operações que estão dentro da capacidade permitida pela especificação, podendo impedir o uso correto dos veículos. Prioridade alta porque afeta diretamente a validação de cotações e agendamentos.

**Causa provável**

Em `app/regras.py`, a validação utiliza uma comparação `>=` para rejeitar o peso. O correto, conforme a RN04, seria rejeitar apenas valores estritamente maiores que a capacidade máxima.

---

## DEF-05 — Adicional de carga perigosa aplicado incorretamente

| Campo             | Valor                                                                                                                                  |
| ----------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| Regra violada     | RN06                                                                                                                                   |
| Severidade        | Alta                                                                                                                                   |
| Prioridade        | Alta                                                                                                                                   |
| Versão            | 1.3.0                                                                                                                                  |
| Teste que detecta | `tests/test_rn06.py::test_ct_032_perigosa_abaixo_de_1000_km` e `tests/test_rn06.py::test_ct_033_perigosa_acima_de_1000_km_com_pedagio` |

**Pré-condições**

API disponível para realizar uma cotação com `carga_perigosa=true`.

**Passos para reproduzir**

```bash
pytest -v tests/test_rn06.py::test_ct_032_perigosa_abaixo_de_1000_km tests/test_rn06.py::test_ct_033_perigosa_acima_de_1000_km_com_pedagio
```

**Resultado esperado**

A RN06 determina que o adicional de 20% para carga perigosa incida somente sobre o componente calculado pela distância percorrida, e não sobre a parcela fixa de carga e descarga.

A fórmula esperada é:

`frete = (custo_por_km × distância × 1,20) + carga_descarga`

Quando aplicável, o desconto de longa distância deve ser considerado conforme a regra especificada.

**Resultado obtido**

Os dois testes foram marcados como `XFAIL`. A implementação aplica o adicional de 20% sobre o valor completo do frete, incluindo a parcela de carga e descarga.

**Evidência**

```text
XFAIL tests/test_rn06.py::test_ct_032_perigosa_abaixo_de_1000_km
XFAIL tests/test_rn06.py::test_ct_033_perigosa_acima_de_1000_km_com_pedagio
```

**Justificativa da severidade e da prioridade**

Severidade alta porque provoca divergências nos valores cobrados em operações com carga perigosa. Prioridade alta porque afeta diretamente o cálculo financeiro apresentado ao cliente.

**Causa provável**

Em `app/calculo.py`, o adicional é aplicado à variável `frete` inteira:

`frete = frete * (1 + float(config.ADICIONAL_CARGA_PERIGOSA))`

A aplicação deveria considerar somente o componente de distância.

---

## DEF-06 — Desconto de longa distância não aplicado em exatamente 1.000 km

| Campo             | Valor                                                                     |
| ----------------- | ------------------------------------------------------------------------- |
| Regra violada     | RN06                                                                      |
| Severidade        | Média                                                                     |
| Prioridade        | Alta                                                                      |
| Versão            | 1.3.0                                                                     |
| Teste que detecta | `tests/test_rn06.py::test_ct_031_sem_perigosa_em_1000_km_recebe_desconto` |

**Pré-condições**

API disponível para realizar cotação de uma viagem com distância exatamente igual a 1.000 km e sem carga perigosa.

**Passos para reproduzir**

```bash
pytest -v tests/test_rn06.py::test_ct_031_sem_perigosa_em_1000_km_recebe_desconto
```

**Resultado esperado**

A RN06 determina que viagens a partir de 1.000 km, inclusive, recebam desconto de 10% sobre o frete.

Portanto, uma viagem de exatamente 1.000 km deve receber o desconto.

**Resultado obtido**

O teste foi marcado como `XFAIL`. A implementação não aplica o desconto quando a distância é exatamente 1.000 km.

**Evidência**

```text
XFAIL tests/test_rn06.py::test_ct_031_sem_perigosa_em_1000_km_recebe_desconto
```

**Justificativa da severidade e da prioridade**

Severidade média porque o problema afeta uma condição específica de cálculo, mas pode gerar cobrança acima do valor previsto. Prioridade alta porque envolve diretamente valores financeiros e uma regra explícita de precificação.

**Causa provável**

Em `app/calculo.py`, a condição utiliza `distancia > config.DISTANCIA_DESCONTO_KM`. A regra exige que a comparação inclua também a igualdade.

---

## DEF-07 — Pedágio do BITREM calculado com quantidade incorreta de eixos

| Campo             | Valor                                                                  |
| ----------------- | ---------------------------------------------------------------------- |
| Regra violada     | RN04 / RN07                                                            |
| Severidade        | Alta                                                                   |
| Prioridade        | Alta                                                                   |
| Versão            | 1.3.0                                                                  |
| Teste que detecta | `tests/test_rn05.py::test_ct_027_distancia_maxima_de_3000_km_e_aceita` |

**Pré-condições**

API disponível para realizar cotação de um BITREM, utilizando 3.000 km de distância e 50 praças de pedágio.

**Passos para reproduzir**

```bash
pytest -v tests/test_rn05.py::test_ct_027_distancia_maxima_de_3000_km_e_aceita
```

**Resultado esperado**

A RN04 informa que o BITREM possui 7 eixos. Pela RN07, o pedágio deve ser calculado considerando a quantidade de eixos do veículo.

Cálculo esperado:

- Pedágio: 7,40 × 7 × 50 = R$ 2.590,00.
- Frete esperado no caso de 3.000 km: R$ 17.046,00.
- Valor total esperado: R$ 19.636,00.

**Resultado obtido**

O teste foi marcado como `XFAIL`. A configuração utilizada pela aplicação considera 6 eixos para o BITREM, resultando em pedágio inferior ao especificado.

Com 6 eixos, o pedágio calculado é R$ 2.220,00.

**Evidência**

```text
XFAIL tests/test_rn05.py::test_ct_027_distancia_maxima_de_3000_km_e_aceita
```

**Justificativa da severidade e da prioridade**

Severidade alta porque o erro altera diretamente o valor do pedágio e o total da cotação. Prioridade alta porque afeta operações com BITREM e pode gerar cobrança incorreta.

**Causa provável**

Em `app/config.py`, a configuração `EIXOS_PEDAGIO` define o BITREM com 6 eixos, enquanto a especificação informa 7.

---

## DEF-08 — Arredondamento financeiro não segue o método meio para cima

| Campo             | Valor                                                           |
| ----------------- | --------------------------------------------------------------- |
| Regra violada     | RN06 / RN07                                                     |
| Severidade        | Alta                                                            |
| Prioridade        | Alta                                                            |
| Versão            | 1.3.0                                                           |
| Teste que detecta | `tests/test_rn06.py::test_ct_089_arredondamento_meio_para_cima` |

**Pré-condições**

API disponível para realizar uma cotação cujo resultado intermediário exija arredondamento na terceira casa decimal.

**Passos para reproduzir**

```bash
pytest -v tests/test_rn06.py::test_ct_089_arredondamento_meio_para_cima
```

**Resultado esperado**

A especificação determina que os valores financeiros sejam arredondados para duas casas decimais utilizando o método meio para cima (`ROUND_HALF_UP`).

No caso testado, o valor calculado é R$ 1.976,175, que deve resultar em R$ 1.976,18.

**Resultado obtido**

O teste foi marcado como `XFAIL`. A implementação retorna R$ 1.976,17, divergindo do arredondamento especificado.

**Evidência**

```text
XFAIL tests/test_rn06.py::test_ct_089_arredondamento_meio_para_cima
```

**Justificativa da severidade e da prioridade**

Severidade alta porque pode produzir valores financeiros diferentes dos previstos, inclusive em operações legítimas. Prioridade alta porque o cálculo financeiro é uma funcionalidade central da API.

**Causa provável**

Em `app/calculo.py`, os valores são convertidos para `float` e arredondados com a função `round()`, que não implementa necessariamente o comportamento meio para cima exigido pela especificação.

---

## DEF-09 — Data de partida a exatamente 90 dias é rejeitada

| Campo             | Valor                                                       |
| ----------------- | ----------------------------------------------------------- |
| Regra violada     | RN08                                                        |
| Severidade        | Média                                                       |
| Prioridade        | Média                                                       |
| Versão            | 1.3.0                                                       |
| Teste que detecta | `tests/test_rn08.py::test_ct_038_data_com_90_dias_e_aceita` |

**Pré-condições**

Relógio controlado pelo teste, com data de referência conhecida.

**Passos para reproduzir**

```bash
pytest -v tests/test_rn08.py::test_ct_038_data_com_90_dias_e_aceita
```

**Resultado esperado**

A RN08 permite agendamento para datas de até 90 dias à frente, inclusive. Portanto, uma data exatamente 90 dias após a data atual deve ser aceita.

**Resultado obtido**

O teste foi marcado como `XFAIL`. A implementação rejeita a data que está exatamente 90 dias à frente.

**Evidência**

```text
XFAIL tests/test_rn08.py::test_ct_038_data_com_90_dias_e_aceita
```

**Justificativa da severidade e da prioridade**

Severidade média porque impede agendamentos que deveriam ser permitidos, mas não compromete todos os agendamentos. Prioridade média porque afeta uma condição específica da janela de agendamento.

**Causa provável**

Em `app/regras.py`, a validação rejeita datas quando a diferença em dias é maior ou igual a 90. A regra exige rejeição apenas quando a diferença for superior a 90.

---

## DEF-10 — Data atual calculada considerando UTC em vez do fuso de Recife

| Campo             | Valor                                                                                                                                                       |
| ----------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Regra violada     | RN08                                                                                                                                                        |
| Severidade        | Alta                                                                                                                                                        |
| Prioridade        | Alta                                                                                                                                                        |
| Versão            | 1.3.0                                                                                                                                                       |
| Teste que detecta | `tests/test_rn08.py::test_ct_095_hoje_em_recife_apos_virada_do_dia_em_utc` e `tests/test_rn08.py::test_ct_096_hoje_em_recife_antes_da_virada_do_dia_em_utc` |

**Pré-condições**

Relógio controlado pelo teste, utilizando instantes próximos à mudança de data entre UTC e o horário de Recife.

**Passos para reproduzir**

```bash
pytest -v tests/test_rn08.py::test_ct_095_hoje_em_recife_apos_virada_do_dia_em_utc tests/test_rn08.py::test_ct_096_hoje_em_recife_antes_da_virada_do_dia_em_utc
```

**Resultado esperado**

A RN08 determina que a referência de data atual seja calculada utilizando o fuso `America/Recife`.

Assim, a validação deve considerar a data local de Recife, mesmo quando essa data for diferente da data UTC.

**Resultado obtido**

Os dois testes foram marcados como `XFAIL`. A implementação utiliza diretamente a data obtida em UTC, podendo considerar incorretamente se uma data de partida está no passado ou no presente.

**Evidência**

```text
XFAIL tests/test_rn08.py::test_ct_095_hoje_em_recife_apos_virada_do_dia_em_utc
XFAIL tests/test_rn08.py::test_ct_096_hoje_em_recife_antes_da_virada_do_dia_em_utc
```

**Justificativa da severidade e da prioridade**

Severidade alta porque pode rejeitar agendamentos válidos ou aceitar datas que já passaram, dependendo do horário da solicitação. Prioridade alta porque afeta uma validação obrigatória para criação de viagens.

**Causa provável**

Em `app/regras.py`, a data atual é obtida com `relogio.agora_utc().date()`, sem conversão para o fuso `America/Recife`.

---

## DEF-11 — Viagem em trânsito pode ser cancelada

| Campo             | Valor                                                  |
| ----------------- | ------------------------------------------------------ |
| Regra violada     | RN09                                                   |
| Severidade        | Alta                                                   |
| Prioridade        | Alta                                                   |
| Versão            | 1.3.0                                                  |
| Teste que detecta | `tests/test_rn09.py::test_transicao_de_status[CT-045]` |

**Pré-condições**

Deve existir uma viagem com status `EM_TRANSITO`.

**Passos para reproduzir**

```bash
pytest -v 'tests/test_rn09.py::test_transicao_de_status[CT-045]'
```

**Resultado esperado**

A RN09 estabelece que somente viagens com status `AGENDADA` podem ser canceladas.

Uma tentativa de alterar uma viagem de `EM_TRANSITO` para `CANCELADA` deve retornar HTTP 409, mantendo o status original.

**Resultado obtido**

O teste foi marcado como `XFAIL`. A implementação permite a transição de `EM_TRANSITO` para `CANCELADA`.

**Evidência**

```text
XFAIL tests/test_rn09.py::test_transicao_de_status[CT-045]
```

**Justificativa da severidade e da prioridade**

Severidade alta porque permite uma transição de estado proibida pela regra de negócio, comprometendo a consistência do ciclo de vida da viagem. Prioridade alta porque afeta o controle operacional das viagens.

**Causa provável**

Em `app/regras.py`, a estrutura `TRANSICOES` inclui `StatusViagem.CANCELADA` entre as transições permitidas para `StatusViagem.EM_TRANSITO`.

---

## DEF-12 — Motorista com viagem em trânsito pode receber outro agendamento na mesma data

| Campo             | Valor                                                             |
| ----------------- | ----------------------------------------------------------------- |
| Regra violada     | RN10                                                              |
| Severidade        | Alta                                                              |
| Prioridade        | Alta                                                              |
| Versão            | 1.3.0                                                             |
| Teste que detecta | `tests/test_rn10.py::test_ct_052_conflito_com_viagem_em_transito` |

**Pré-condições**

Deve existir uma viagem ativa do motorista, com status `EM_TRANSITO`, para determinada data.

**Passos para reproduzir**

```bash
pytest -v tests/test_rn10.py::test_ct_052_conflito_com_viagem_em_transito
```

**Resultado esperado**

A RN10 determina que um motorista não pode possuir mais de uma viagem ativa na mesma data. A regra considera como ativas as viagens `AGENDADA` e `EM_TRANSITO`.

Portanto, uma nova viagem para o mesmo CPF e data deve retornar HTTP 409.

**Resultado obtido**

O teste foi marcado como `XFAIL`. A implementação permite criar outra viagem para o mesmo motorista e data quando a primeira está em trânsito.

**Evidência**

```text
XFAIL tests/test_rn10.py::test_ct_052_conflito_com_viagem_em_transito
```

**Justificativa da severidade e da prioridade**

Severidade alta porque permite que um mesmo motorista seja associado a duas viagens ativas simultaneamente na mesma data. Prioridade alta porque compromete a consistência dos agendamentos e pode gerar conflitos operacionais.

**Causa provável**

Em `app/regras.py`, o conjunto `STATUS_ATIVOS` contém apenas `StatusViagem.AGENDADA`, deixando de considerar `StatusViagem.EM_TRANSITO`.

---

## DEF-13 — Carga perigosa aceita sem confirmação de habilitação MOPP

| Campo             | Valor                                                                   |
| ----------------- | ----------------------------------------------------------------------- |
| Regra violada     | RN11                                                                    |
| Severidade        | Alta                                                                    |
| Prioridade        | Alta                                                                    |
| Versão            | 1.3.0                                                                   |
| Teste que detecta | `tests/test_rn11.py::test_ct_075_perigosa_com_mopp_omitido_e_rejeitada` |

**Pré-condições**

API disponível para criação de viagem com `carga_perigosa=true`, sem informar o campo `motorista_mopp`.

**Passos para reproduzir**

```bash
pytest -v tests/test_rn11.py::test_ct_075_perigosa_com_mopp_omitido_e_rejeitada
```

**Resultado esperado**

A RN11 determina que cargas perigosas exigem motorista com habilitação MOPP. Quando o campo não é informado, a solicitação não deve ser considerada como confirmação de que o motorista possui a habilitação.

A solicitação deve retornar HTTP 422.

**Resultado obtido**

O teste foi marcado como `XFAIL`. A implementação aceita a criação da viagem mesmo quando `motorista_mopp` não é informado.

**Evidência**

```text
XFAIL tests/test_rn11.py::test_ct_075_perigosa_com_mopp_omitido_e_rejeitada
```

**Justificativa da severidade e da prioridade**

Severidade alta porque permite o agendamento de transporte de carga perigosa sem confirmação de um requisito obrigatório do motorista. Prioridade alta devido à importância operacional e de segurança dessa validação.

**Causa provável**

Em `app/modelos.py`, `motorista_mopp` é definido como opcional e recebe `None` por padrão. Em `app/regras.py`, a validação rejeita somente quando o valor é explicitamente `False`, permitindo que `None` passe pela verificação.

---

## DEF-14 — Quantidade total de páginas calculada incorretamente

| Campo             | Valor                                                                                                                                            |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| Regra violada     | RF04                                                                                                                                             |
| Severidade        | Alta                                                                                                                                             |
| Prioridade        | Alta                                                                                                                                             |
| Versão            | 1.3.0                                                                                                                                            |
| Teste que detecta | `tests/test_rf03_rf04.py::test_ct_060_total_de_paginas_de_23_itens` e `tests/test_rf03_rf04.py::test_ct_109_onze_itens_precisam_de_duas_paginas` |

**Pré-condições**

API disponível e viagens cadastradas em quantidade superior ao tamanho de página utilizado na consulta.

**Passos para reproduzir**

```bash
pytest -v tests/test_rf03_rf04.py::test_ct_060_total_de_paginas_de_23_itens tests/test_rf03_rf04.py::test_ct_109_onze_itens_precisam_de_duas_paginas
```

**Resultado esperado**

A RF04 determina que `total_paginas` corresponda ao arredondamento para cima da divisão entre o total de itens e o tamanho da página.

Exemplos:

- 23 itens com tamanho 10: 3 páginas;
- 11 itens com tamanho 10: 2 páginas.

**Resultado obtido**

Os testes foram marcados como `XFAIL`. A implementação utiliza divisão inteira, descartando a parte decimal e retornando uma quantidade de páginas inferior à necessária.

**Evidência**

```text
XFAIL tests/test_rf03_rf04.py::test_ct_060_total_de_paginas_de_23_itens
XFAIL tests/test_rf03_rf04.py::test_ct_109_onze_itens_precisam_de_duas_paginas
```

**Justificativa da severidade e da prioridade**

Severidade alta porque a API informa uma quantidade incorreta de páginas, podendo impedir que clientes descubram ou consultem todos os registros disponíveis. Prioridade alta porque compromete diretamente a funcionalidade de listagem e paginação.

**Causa provável**

Em `app/main.py`, o cálculo utiliza `total // tamanho`, que realiza divisão inteira. A quantidade de páginas deveria utilizar arredondamento para cima.

---

## DEF-15 — Filtro de viagens por placa não aplica normalização

| Campo             | Valor                                                                 |
| ----------------- | --------------------------------------------------------------------- |
| Regra violada     | RN01 / RF04                                                           |
| Severidade        | Média                                                                 |
| Prioridade        | Média                                                                 |
| Versão            | 1.3.0                                                                 |
| Teste que detecta | `tests/test_rf03_rf04.py::test_ct_059_filtro_por_placa_e_normalizado` |

**Pré-condições**

Deve existir uma viagem cadastrada com placa normalizada.

**Passos para reproduzir**

```bash
pytest -v tests/test_rf03_rf04.py::test_ct_059_filtro_por_placa_e_normalizado
```

**Resultado esperado**

A RN01 estabelece que placas sejam normalizadas, removendo hífens e convertendo letras para maiúsculas. A RF04 permite filtrar viagens por placa.

Portanto, o filtro deve localizar a mesma viagem independentemente de o usuário informar a placa com hífen ou letras minúsculas.

**Resultado obtido**

O teste foi marcado como `XFAIL`. A implementação compara diretamente o valor recebido no filtro com a placa armazenada, sem aplicar normalização.

**Evidência**

```text
XFAIL tests/test_rf03_rf04.py::test_ct_059_filtro_por_placa_e_normalizado
```

**Justificativa da severidade e da prioridade**

Severidade média porque dificulta a localização de viagens que possuem placa válida, mas são consultadas com outra formatação. Prioridade média porque existe a possibilidade de contornar o problema informando a placa já normalizada.

**Causa provável**

Em `app/main.py`, na função `listar_viagens()`, o filtro utiliza uma comparação direta entre `v["placa"]` e `placa`, sem chamar a função de normalização.

---

## DEF-16 — Status desconhecido no PATCH provoca erro 500 em vez de 422

| Campo             | Valor                                                            |
| ----------------- | ---------------------------------------------------------------- |
| Regra violada     | RF05                                                             |
| Severidade        | Média                                                            |
| Prioridade        | Alta                                                             |
| Versão            | 1.3.0                                                            |
| Teste que detecta | `tests/test_rn09.py::test_ct_050_status_inexistente_retorna_422` |

**Pré-condições**

Deve existir uma viagem cadastrada para receber uma atualização de status.

**Passos para reproduzir**

```bash
pytest -v tests/test_rn09.py::test_ct_050_status_inexistente_retorna_422
```

**Resultado esperado**

A RF05 determina que um status desconhecido seja rejeitado com HTTP 422, indicando que o valor informado é inválido.

A resposta deve seguir o formato padronizado de erros:

`{"erros":[{"campo":"status","mensagem":"..."}]}`

**Resultado obtido**

O teste foi marcado como `XFAIL`. A implementação tenta acessar o status informado diretamente pelo enum `StatusViagem`. Quando o valor não existe, ocorre um `KeyError`, resultando em erro interno HTTP 500.

**Evidência**

```text
XFAIL tests/test_rn09.py::test_ct_050_status_inexistente_retorna_422
```

**Justificativa da severidade e da prioridade**

Severidade média porque uma entrada inválida provoca uma resposta de erro interno em vez de uma rejeição de validação apropriada. Prioridade alta porque a correção é importante para garantir o contrato da API e evitar respostas 500 indevidas.

**Causa provável**

Em `app/main.py`, na função `alterar_status()`, a conversão `StatusViagem[entrada.status]` não trata o caso em que o status informado não existe.

---

## DEF-17 — Respostas 404 não seguem o formato padronizado de erros

| Campo             | Valor                                                                                                                                                                 |
| ----------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Regra violada     | RF03 / RF05                                                                                                                                                           |
| Severidade        | Média                                                                                                                                                                 |
| Prioridade        | Alta                                                                                                                                                                  |
| Versão            | 1.3.0                                                                                                                                                                 |
| Teste que detecta | `tests/test_rf03_rf04.py::test_ct_058_viagem_inexistente_retorna_404_no_formato_padrao` e `tests/test_rf05_rf06.py::test_ct_062_alterar_status_de_viagem_inexistente` |

**Pré-condições**

API disponível. A solicitação deve consultar ou alterar uma viagem cujo identificador não exista.

**Passos para reproduzir**

```bash
pytest -v tests/test_rf03_rf04.py::test_ct_058_viagem_inexistente_retorna_404_no_formato_padrao tests/test_rf05_rf06.py::test_ct_062_alterar_status_de_viagem_inexistente
```

**Resultado esperado**

A RF03 e a RF05 determinam que a consulta ou alteração de uma viagem inexistente retorne HTTP 404.

A especificação também determina que respostas 404, 409 e 422 utilizem o formato padronizado:

`{"erros":[{"campo":"...","mensagem":"..."}]}`

**Resultado obtido**

Os testes foram marcados como `XFAIL`. A aplicação retorna o formato padrão de exceção do FastAPI, utilizando a propriedade `detail`, em vez da propriedade `erros`.

**Evidência**

```text
XFAIL tests/test_rf03_rf04.py::test_ct_058_viagem_inexistente_retorna_404_no_formato_padrao
XFAIL tests/test_rf05_rf06.py::test_ct_062_alterar_status_de_viagem_inexistente
```

**Justificativa da severidade e da prioridade**

Severidade média porque o código HTTP está correto, mas o corpo da resposta não segue o contrato estabelecido. Prioridade alta porque a inconsistência pode dificultar o tratamento padronizado de erros por sistemas clientes que consomem a API.

**Causa provável**

Em `app/main.py`, as funções `obter_viagem()` e `alterar_status()` lançam `HTTPException` com status 404. O tratamento global existente para erros de validação não padroniza essas exceções.

---

# Resumo da execução

| Resultado                        | Quantidade |
| -------------------------------- | ---------: |
| Testes aprovados                 |         99 |
| Testes XFAIL                     |         26 |
| Testes XPASS                     |          0 |
| Total de testes                  |        125 |
| Grupos de defeitos identificados |         17 |

**Observação:** alguns defeitos são detectados por mais de um caso de teste. Por isso, a quantidade de defeitos identificados não corresponde à quantidade de testes XFAIL.

Os defeitos foram agrupados por causa provável e regra de negócio violada, evitando relatórios duplicados para o mesmo problema.

**Critério de classificação:** a severidade representa o impacto funcional ou operacional do defeito. A prioridade representa a urgência recomendada para sua correção, considerando o impacto sobre as funcionalidades e o contrato da API.

**Comando utilizado para execução da suíte:**

```bash
pytest -v
```
