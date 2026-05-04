
---

# 2. `rag_docs/02_regras_negocio.md`

Cole:

```md
# Regras de Negócio do Agente Executivo

Este documento descreve as regras de negócio aplicadas pelo Corporate Analytics Agent ao interpretar métricas executivas.

## Regra de Receita Confirmada

A receita realizada deve considerar somente vendas confirmadas.

Vendas com os seguintes status não devem compor a receita realizada:

- cancelado
- pendente
- em aberto
- rascunho
- inválido

Justificativa:

A análise executiva precisa refletir valores efetivamente confirmados, evitando superestimar o desempenho comercial.

## Regra de Comparação com Meta

Toda análise de meta deve comparar a receita realizada contra a meta de receita do mesmo período e da mesma área.

Exemplo:

```text
Área Comercial em 28/04/2026:
receita_realizada = R$ 23.000
meta_receita = R$ 25.000
percentual_atingimento = 92%
status_meta = Abaixo da meta