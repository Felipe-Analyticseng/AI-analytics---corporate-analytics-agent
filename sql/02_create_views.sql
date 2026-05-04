CREATE OR REPLACE VIEW ai_agent.vw_executivo_diario AS
SELECT
    v.data_venda AS data,
    a.nome_area AS area,
    SUM(v.valor_venda) AS receita_realizada,
    COALESCE(MAX(m.meta_receita), 0) AS meta_receita,
    CASE
        WHEN COALESCE(MAX(m.meta_receita), 0) = 0 THEN 0
        ELSE ROUND((SUM(v.valor_venda) / MAX(m.meta_receita)) * 100, 2)
    END AS percentual_atingimento,
    COUNT(v.id_venda) AS quantidade_vendas,
    ROUND(AVG(v.valor_venda), 2) AS ticket_medio,
    CASE
        WHEN SUM(v.valor_venda) >= COALESCE(MAX(m.meta_receita), 0)
        THEN 'Meta atingida'
        ELSE 'Abaixo da meta'
    END AS status_meta
FROM ai_agent.fato_vendas v
JOIN ai_agent.dim_area a
    ON v.id_area = a.id_area
LEFT JOIN ai_agent.fato_metas m
    ON v.data_venda = m.data_meta
   AND v.id_area = m.id_area
WHERE v.status = 'confirmado'
GROUP BY
    v.data_venda,
    a.nome_area;