# Declaração de uso de IA

| Ferramenta (e modelo) | Tarefas em que usei           | Como usei                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| --------------------- | ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Claude (Sonnet 5.5)   | Tarefa 2, Tarefa 3 e Tarefa 4 | Para o plano de testes (T2), utilizei o claude em toda a sua composição, me explicando o plano de testes feito, e revisei o que foi enviado; Nos casos de teste, fiz os casos até o RN11, e utilizei a IA para revisar e corrigir o que pudesse, o que me devolveu os casos de RF01 a RF06; E na automação, codei os tests referentes de RN01 a RN11, e utilizei o claude para revisar os códigos, corrigir erros, e fazer os tests de RF01 a RF06.                                               |
| ChatGPT (GPT-6)       | Tarefa 6 e Tarefa 7           | Na tarefa 6, utilizei o GPT para criar o relatório das revisões (05_revisao_ia.md), se baseando no código de test que fiz (test_ia_revisado.py), para isso, ele corrigiu algumas partes e auxiliou a entender a estrutura da revisão; Para a tarefa 6, pedi para que me explicasse cada passo do testes.yml no workflows, para que pudesse ser feito, e também, se baseando nas necessidades de um README e no conteúdo que foi feito no desafio, pedi para que fizesse um README para o desafio. |
| Ambos os modelos      | Revisão                       | Durante todo o desafio, pude contar com a IA para revisão de códigos no geral.                                                                                                                                                                                                                                                                                                                                                                                                                    |

## Principais pedidos (prompts)

### Claude (Sonnet 5.5)

1. Após analisar todos os arquivos, me envie a resolução da T2 (Plano de testes), me devolvendo, junto ao arquivo, a explicação do plano de testes e o que o compõe.
2. Se baseando no csv da T3 que enviei, revise os arquivos, aproveite que já fiz alguns tests, e utilize isso para me devolver como resposta um feedback do que foi revisado e do que pode ser ajustado
3. Após os ajustes e revisões, mostre o que há de errado com os códigos dos tests, e se é possível adicionar mais coisas, deixando a estrutura mais robusta e completa, se possível.

### ChatGPT (GPT-6)

1. Anexei nesse chat a revisão dos tests gerados por ia em python. Acho que está incompleta ou incongruente, então, quero que revise e corrija, que irei analisar.
2. Após essa análise, agora quero que me envie o 05_revisao_ia.md que é pedido na tarefa 7, se baseando nos tests que foram feitos na revisão.
3. Com tudo em mãos, preciso que me dê os passos e exemplificações da criação do testes.yml, e além disso, faça o README.md principal do código, substituindo o conteúdo que já está nele, pelas necessidades padrões de um README.

## O que conferi, corrigi ou descartei

- Durante todos os prompts pedidos, sempre conferi se havia erros nas palavras, se haviam lacunas que não condiziam com o que foi pedido e também revisei cada linha de código, mesmo que eu já tivesse feito a base anteriormente. Tudo que foi feito pela IA foi revisado por um humano. Além das coisas que citei, todo o restante fui eu que fiz, apenas com revisões da IA para um auxílio maior durante o processo.

## Reflexão: onde a IA ajudou e onde atrapalhou

Em alguns momentos na execução do desafio, houveram tarefas que eu não tinha tanto conhecimento prévio para executar em um intervalo de 10h, logo, pedi para que a IA fizesse, e que eu entendesse sua utilização durante a própria criação das ferramentas, como o próprio testes.yml, ou o plano de testes. No geral, a IA foi útil para que eu não gastasse tanto tempo do desafio lendo documentações ou assistindo video-aulas sobre o que eu não entendia.
