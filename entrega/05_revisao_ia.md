# T6 — Revisão dos Testes Gerados por IA

## 1. Objetivo

O objetivo desta atividade é revisar criticamente os testes presentes em `revisao_ia/test_gerado_por_ia.py`, verificando se eles realmente validam os comportamentos definidos na especificação da RotaCerta API v1.3.

A revisão considera os seguintes aspectos:

- Correção do resultado esperado (_oráculo de teste_);
- Isolamento entre testes;
- Determinismo dos dados;
- Qualidade e precisão das asserções;
- Adequação dos dados de entrada;
- Correspondência entre o nome do teste e o comportamento efetivamente validado.

O arquivo original foi preservado. As correções foram propostas em um arquivo separado.

---

## 2. Análise individual dos testes

### 2.1 `test_frete_carreta_carga_perigosa()`

**Decisão: Modificar.**

O teste possui um problema no resultado esperado. Para uma CARRETA percorrendo 100 km com carga perigosa:

- Componente de distância: 4,90 × 100 = R$ 490,00.
- Adicional de 20%: 490 × 0,20 = R$ 98,00.
- Carga e descarga: R$ 260,00.
- Frete esperado: 490 + 98 + 260 = **R$ 848,00**.

O teste original espera R$ 900,00. Esse valor é obtido quando o adicional de 20% é aplicado sobre o frete completo, incluindo carga e descarga, contrariando a RN06.

Além disso, o teste original não verifica o valor total nem os demais campos relevantes da resposta.

**Correção proposta:** alterar o resultado esperado para R$ 848,00 e validar os campos da resposta. Como a implementação atual apresenta o defeito DEF-05, o teste corrigido deve permanecer marcado como `xfail` até a correção da aplicação.

### 2.2 `test_criar_viagem()`

**Decisão: Modificar.**

O teste original aceita três códigos de resposta:

```python
assert r.status_code in (200, 201, 422)
```

Essa asserção é excessivamente permissiva. Uma criação válida deve retornar especificamente HTTP 201, conforme RF02.

Ao aceitar HTTP 422, o teste permite que uma falha de validação seja considerada sucesso.

**Correção proposta:** utilizar dados válidos e determinísticos e exigir exatamente HTTP 201. Também verificar informações relevantes da viagem criada, como status inicial e identificador.

### 2.3 `test_listar_viagens_retorna_a_viagem_criada()`

**Decisão: Modificar.**

O teste original pressupõe que exista exatamente uma viagem cadastrada:

```python
assert r.json()["total_itens"] == 1
```

Entretanto, ele não cria essa viagem. Portanto, depende do estado deixado por outro teste, o que viola o princípio de isolamento.

A ordem de execução pode alterar o resultado, tornando o teste instável.

**Correção proposta:** criar uma viagem dentro do próprio teste e, em seguida, consultar a listagem. Utilizar a fixture `client`, que limpa o repositório antes e depois da execução.

### 2.4 `test_cancelar_viagem_em_transito()`

**Decisão: Modificar.**

O teste original espera que uma viagem em trânsito possa ser cancelada:

```python
assert r.status_code == 200
assert r.json()["status"] == "CANCELADA"
```

Essa expectativa contraria a RN09. A especificação determina que somente viagens com status `AGENDADA` podem ser canceladas.

Uma tentativa de cancelar uma viagem `EM_TRANSITO` deve retornar HTTP 409, mantendo o status original.

**Correção proposta:** criar a viagem, alterar seu status para `EM_TRANSITO` e tentar cancelá-la. O teste deve verificar HTTP 409, o formato da resposta de erro e a permanência do status `EM_TRANSITO`.

Como a implementação atual apresenta o DEF-11, o teste corrigido deve ser marcado como `xfail`.

### 2.5 `test_placas_validas()`

**Decisão: Remover e substituir.**

O teste original não verifica placas.

Apesar de iterar sobre diferentes valores de placa, a variável do laço não é utilizada na requisição. O teste envia uma cotação, e não uma criação de viagem, portanto nenhum campo de placa é validado.

Outro problema é a captura de `AssertionError`:

```python
except AssertionError:
    pass
```

Isso faz com que falhas nas asserções sejam ignoradas, permitindo que o teste termine sem verificar corretamente o comportamento.

Além disso, a lista original contém `AB12345`, que não corresponde aos formatos válidos definidos na RN01.

**Correção proposta:** criar testes específicos para os formatos antigos e Mercosul, utilizando a rota de criação de viagens. Separar os casos válidos dos inválidos e verificar o resultado de cada solicitação.

### 2.6 `test_cpf_valido_e_aceito()`

**Decisão: Modificar.**

O teste original utiliza `unittest.mock.patch` para forçar a função `cpf_valido()` a retornar `True`.

Isso remove justamente a validação que deveria ser testada. Dessa forma, o teste não comprova que o algoritmo de CPF funciona.

A asserção também é permissiva:

```python
assert r.status_code != 422 or "motorista_cpf" not in str(r.json())
```

Ela permite respostas que não representam necessariamente uma criação válida.

**Correção proposta:** utilizar um CPF válido conhecido, sem mock, e exigir HTTP 201. Verificar também se o CPF foi armazenado normalizado, contendo somente os 11 dígitos.

### 2.7 `test_peso_maximo_carreta()`

**Decisão: Modificar.**

O teste original utiliza peso de 33.001 kg e espera HTTP 422. Esse comportamento está de acordo com a RN04, pois a capacidade máxima da CARRETA é de 33.000 kg.

Entretanto, o teste não verifica o limite máximo aceito. Também utiliza dados fixos sem aproveitar as fixtures disponíveis para garantir isolamento e determinismo.

**Correção proposta:** manter a verificação de rejeição para 33.001 kg, utilizando `payload_viagem` e o relógio controlado. A aceitação de exatamente 33.000 kg deve ser verificada separadamente, como já ocorre nos casos CT-021 e relacionados.

### 2.8 `test_tipo_veiculo_invalido()`

**Decisão: Manter com pequenos ajustes.**

Esse é o teste mais adequado do arquivo original.

Ele envia um tipo de veículo inexistente e verifica:

- HTTP 422;
- Campo de erro igual a `tipo_veiculo`.

Essas verificações estão de acordo com a especificação.

**Correção proposta:** manter a intenção original e reforçar a verificação do corpo de erro, garantindo que a resposta contenha a estrutura `erros` estabelecida pelo contrato da API.

---

## 3. Problemas gerais encontrados

Além dos problemas individuais, foram identificadas falhas de qualidade que comprometem a confiabilidade da suíte original.

| Problema                           | Consequência                                             |
| ---------------------------------- | -------------------------------------------------------- |
| Cliente global compartilhado       | Pode acumular estado entre testes                        |
| Ausência de limpeza do repositório | Testes podem depender da ordem de execução               |
| Uso de `date.today()`              | Resultados podem variar conforme o dia da execução       |
| Asserções permissivas              | Falhas reais podem ser consideradas sucesso              |
| Mock da função de CPF              | Impede testar a validação real                           |
| Captura de `AssertionError`        | Oculta falhas dos testes                                 |
| Dados de entrada não utilizados    | O teste não verifica o comportamento anunciado           |
| Resultado esperado incorreto       | Pode aprovar uma implementação que viola a especificação |

### Determinismo

O teste original utiliza:

```python
date.today() + timedelta(days=10)
```

Isso torna a data dependente do relógio real da máquina.

A suíte principal já possui fixtures que controlam o relógio, permitindo utilizar uma referência temporal fixa e reproduzível.

### Isolamento

O uso de um `TestClient` global, combinado com o repositório em memória da aplicação, permite que dados criados por um teste permaneçam disponíveis para os seguintes.

A fixture `client` existente em `conftest.py` resolve esse problema ao limpar o repositório antes e depois de cada teste.

---

## 4. Resultado da revisão

| Teste original                                | Decisão              |
| --------------------------------------------- | -------------------- |
| `test_frete_carreta_carga_perigosa`           | Modificar            |
| `test_criar_viagem`                           | Modificar            |
| `test_listar_viagens_retorna_a_viagem_criada` | Modificar            |
| `test_cancelar_viagem_em_transito`            | Modificar            |
| `test_placas_validas`                         | Remover e substituir |
| `test_cpf_valido_e_aceito`                    | Modificar            |
| `test_peso_maximo_carreta`                    | Modificar            |
| `test_tipo_veiculo_invalido`                  | Manter com ajustes   |

## 5. Conclusão

A revisão demonstrou que a geração de testes por IA não garante, por si só, a qualidade da suíte.

Os principais problemas encontrados foram expectativas incompatíveis com a especificação, ausência de isolamento, dependência de datas reais, mocks que eliminam a validação testada e asserções permissivas.

Os testes foram reorganizados para utilizar as fixtures existentes, exigir resultados específicos e validar os comportamentos descritos nas regras de negócio.

O arquivo original `revisao_ia/test_gerado_por_ia.py` foi preservado, e a versão revisada foi separada para permitir comparação e rastreabilidade.

A responsabilidade pela validação final dos testes permanece com o desenvolvedor, que deve garantir que cada cenário represente corretamente a especificação da API.
