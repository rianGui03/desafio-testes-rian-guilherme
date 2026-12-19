# Relatório de testes — RotaCerta v1.3

**Para:** Gerente de produto · **Data:** 18/12/2026 · **Autor(a):** Rian Guilherme

## Resumo (3 a 5 linhas)

Foi feita uma atividade de testes para verificar as funcionalidades e a qualidade da API RotaCerta v1.3, analisando os principais requisitos funcionais e regras de negócio descritos na especificação. Foram elaborados casos de teste e foi implementada uma suíte automatizada com pytest, com 17 defeitos identificados na implementação atual. Quando analisado o comportamento atual, em comparação com o comportamento esperado, notamos que a API ainda apresenta riscos que precisam ser tratados antes da sua liberação.

## O que foi testado e como

Os testes foram desenvolvidos utilizando Python, pytest e FastAPI TestClient, permitindo realizar requisições HTTP diretamente à aplicação e verificar suas respostas.

A estratégia contemplou:

- Cotações (RF01): validação dos dados de entrada, cálculo do frete, pedágios e valor total.
- Criação de viagens (RF02): validação dos dados do veículo, motorista, origem, destino e data de partida.
- Consulta de viagens (RF03): verificação de consultas por identificador e tratamento de registros inexistentes.
- Listagem de viagens (RF04): validação de filtros, paginação, ordenação e quantidade de páginas.
- Alteração de status (RF05): verificação das transições permitidas e proibidas do ciclo de vida das viagens.
- Saúde e reinicialização (RF06): verificação dos endpoints de saúde e reset da aplicação.
- Regras de negócio (RN01–RN11): validação de placas, CPF, capacidade dos veículos, distância, datas, cálculos financeiros, pedágios, transições de status, conflitos de viagens e exigência de MOPP.

As técnicas utilizadas foram as de partição de equivalência, valores-limite, tabelas de decisão e transcrição de estados.

A suíte também utiliza fixtures para isolamento dos testes, limpeza dos dados, construção de payloads e controle do relógio, tornando os cenários mais previsíveis e reproduzíveis.

Os defeitos identificados foram registrados como testes com xfail, utilizando identificadores DEF-01 a DEF-17. Dessa forma, os testes documentam comportamentos incorretos conhecidos sem provocar falhas na execução geral da suíte enquanto a implementação permanecer sem correção.

Também foi realizada a revisão dos testes originalmente gerados por IA, com criação de uma versão revisada em tests/test_ia_revisado.py, preservando o arquivo original.

## Defeitos encontrados por severidade

| Severidade | Quantidade | IDs                                                                     |
| ---------- | ---------- | ----------------------------------------------------------------------- |
| Alta       | 8          | DEF-02, DEF-03, DEF-04, DEF-05, DEF-09, DEF-10, DEF-11, DEF-12          |
| Média      | 9          | DEF-01, DDEF-06, DEF-07, DEF-08, DEF-13, DEF-14, DEF-15, DEF-16, DEF-17 |
| Baixa      | 0          | -                                                                       |
| Total      | 17         | DEF-01 a DEF-17                                                         |

## Cobertura alcançada e o que ficou sem teste

A suíte automatizada principal apresentou, em uma execução registrada:

- **99 testes aprovados (PASSED);**
- **26 testes com falhas esperadas (XFAILED);**
- **Nenhum teste com falha inesperada (FAILED);**
- **Nenhum teste aprovado inesperadamente (XPASSED).**

Os testes XFAILED correspondem a comportamentos que deveriam funcionar conforme a especificação, mas que apresentam defeitos na implementação atual.

A revisão dos testes gerados por IA também foi validada separadamente, com resultado de 10 testes aprovados e 2 falhas esperadas (XFAILED).

A cobertura percentual de código ainda precisa ser confirmada pelo relatório gerado com pytest-cov. Portanto, não é possível apresentar um percentual confiável neste documento.

Embora os principais requisitos funcionais e regras de negócio tenham sido contemplados, não foi realizada uma validação completa de aspectos como desempenho sob alta concorrência, segurança, resistência a grandes volumes de dados e comportamento em ambiente de produção.

## Riscos remanescentes

Os principais riscos identificados são:

1. **Inconsistência financeira:** erros nos cálculos podem gerar valores de frete e pedágio diferentes dos previstos na especificação.
2. **Integridade das operações:** falhas nas regras de transição e no controle de viagens simultâneas podem permitir operações indevidas.
3. **Validação de informações:** dados inválidos podem ser aceitos, comprometendo a confiabilidade dos registros.
4. **Tratamento de erros:** respostas HTTP fora do padrão especificado podem dificultar a integração com outros sistemas.
5. **Ausência de validação não funcional completa:** desempenho, segurança e comportamento sob concorrência ainda precisam ser avaliados.

Além disso, os defeitos registrados permanecem presentes na versão avaliada. Os testes automatizados permitem identificar esses problemas novamente caso ocorram alterações na aplicação, mas não substituem a correção efetiva da implementação.

## Recomendação sobre a liberação

Após todos os testes e relatórios, a devida recomendação é **não liberar** a API RotaCerta v1.3 para produção.

Apesar da suíte automatizada apresentar resultados consistentes, os 17 grupos de defeitos identificados demonstram divergências relevantes em regras de negócio, cálculos financeiros, validações e controle das viagens.

Recomenda-se priorizar a correção dos defeitos de severidade alta, executar novamente toda a suíte automatizada e verificar se os testes anteriormente classificados como XFAILED passam após as correções.

Após essa etapa, devem ser realizados novos testes de regressão e complementadas as validações de desempenho, segurança e concorrência.

A liberação deverá ocorrer somente quando os requisitos especificados estiverem sendo atendidos, os defeitos críticos e de alta severidade estiverem corrigidos e os critérios de saída dos testes forem satisfeitos.
