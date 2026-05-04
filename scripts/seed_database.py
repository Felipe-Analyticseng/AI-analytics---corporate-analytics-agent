# scripts/seed_database.py

import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL não encontrada no arquivo .env")

engine = create_engine(DATABASE_URL)

with engine.begin() as conn:
    conn.execute(text("TRUNCATE ai_agent.fato_vendas, ai_agent.fato_metas, ai_agent.dim_cliente, ai_agent.dim_area RESTART IDENTITY CASCADE;"))

    conn.execute(text("""
        INSERT INTO ai_agent.dim_area (nome_area) VALUES
        ('Comercial'),
        ('Operações'),
        ('Marketing'),
        ('Enterprise');
    """))

    conn.execute(text("""
        INSERT INTO ai_agent.dim_cliente (nome_cliente, segmento) VALUES
        ('Cliente A', 'Enterprise'),
        ('Cliente B', 'PME'),
        ('Cliente C', 'Enterprise'),
        ('Cliente D', 'Varejo');
    """))

    conn.execute(text("""
        INSERT INTO ai_agent.fato_vendas
        (data_venda, id_area, id_cliente, valor_venda, status) VALUES
        (CURRENT_DATE, 1, 1, 15000, 'confirmado'),
        (CURRENT_DATE, 1, 2, 8000, 'confirmado'),
        (CURRENT_DATE, 2, 3, 12000, 'confirmado'),
        (CURRENT_DATE, 3, 4, 5000, 'confirmado'),
        (CURRENT_DATE - INTERVAL '1 day', 1, 1, 10000, 'confirmado'),
        (CURRENT_DATE - INTERVAL '1 day', 2, 2, 9000, 'confirmado');
    """))

    conn.execute(text("""
        INSERT INTO ai_agent.fato_metas
        (data_meta, id_area, meta_receita) VALUES
        (CURRENT_DATE, 1, 25000),
        (CURRENT_DATE, 2, 15000),
        (CURRENT_DATE, 3, 10000),
        (CURRENT_DATE, 4, 20000),
        (CURRENT_DATE - INTERVAL '1 day', 1, 20000),
        (CURRENT_DATE - INTERVAL '1 day', 2, 12000);
    """))

print("Base de teste carregada com sucesso no schema ai_agent.")