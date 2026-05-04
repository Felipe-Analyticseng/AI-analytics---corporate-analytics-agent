# Definição de Métricas Executivas

Este documento define as principais métricas utilizadas pelo Corporate Analytics Agent para responder perguntas executivas com base em dados estruturados do PostgreSQL.

## Receita Realizada

A métrica `receita_realizada` representa a soma dos valores de vendas confirmadas em determinado período.

Regra de negócio:

- Considerar apenas vendas com status igual a `confirmado`.
- Excluir vendas canceladas.
- Excluir vendas pendentes.
- Excluir vendas em aberto.
- A receita realizada deve ser analisada por data, área, cliente ou produto, quando essas dimensões estiverem disponíveis.

Fórmula conceitual:

```text
receita_realizada = soma(valor_venda) onde status = 'confirmado'