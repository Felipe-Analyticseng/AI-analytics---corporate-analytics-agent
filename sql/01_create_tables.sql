CREATE SCHEMA IF NOT EXISTS ai_agent;

CREATE TABLE IF NOT EXISTS ai_agent.dim_area (
    id_area SERIAL PRIMARY KEY,
    nome_area VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS ai_agent.dim_cliente (
    id_cliente SERIAL PRIMARY KEY,
    nome_cliente VARCHAR(150) NOT NULL,
    segmento VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS ai_agent.fato_vendas (
    id_venda SERIAL PRIMARY KEY,
    data_venda DATE NOT NULL,
    id_area INT REFERENCES ai_agent.dim_area(id_area),
    id_cliente INT REFERENCES ai_agent.dim_cliente(id_cliente),
    valor_venda NUMERIC(14,2) NOT NULL,
    status VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS ai_agent.fato_metas (
    id_meta SERIAL PRIMARY KEY,
    data_meta DATE NOT NULL,
    id_area INT REFERENCES ai_agent.dim_area(id_area),
    meta_receita NUMERIC(14,2) NOT NULL
);

CREATE TABLE IF NOT EXISTS ai_agent.agent_logs (
    id_log SERIAL PRIMARY KEY,
    user_question TEXT NOT NULL,
    detected_intent VARCHAR(100),
    sql_executed TEXT,
    response_text TEXT,
    status VARCHAR(50),
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ai_agent.metric_definitions (
    id_metric SERIAL PRIMARY KEY,
    metric_name VARCHAR(100) NOT NULL,
    business_name VARCHAR(150),
    business_definition TEXT,
    sql_reference TEXT,
    allowed_dimensions TEXT,
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);