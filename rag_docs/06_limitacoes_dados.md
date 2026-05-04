
---

# 6. `rag_docs/06_limitacoes_dados.md`

Cole:

```md
# Limitações dos Dados e Critérios de Confiança

Este documento define limitações conhecidas da base analítica utilizada pelo Corporate Analytics Agent.

## Limitação de Data

A base pode não conter dados para a data atual do sistema.

Quando isso ocorrer, o agente pode utilizar a última data disponível, desde que informe isso na resposta.

Exemplo:

```text
Na última data disponível...