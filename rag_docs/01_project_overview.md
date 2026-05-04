# Project Overview — PySpark Lakehouse Corporate Analytics Agent

This project is an end-to-end analytics portfolio solution that combines Data Engineering, Analytics Engineering, API development and AI-powered analytics.

The solution simulates a corporate Lakehouse architecture using PySpark and Medallion Architecture. Raw CSV files are processed through Bronze, Silver and Gold layers. The Gold layer is loaded into PostgreSQL as a serving layer and exposed through FastAPI endpoints. On top of this trusted analytical layer, a Corporate Analytics Agent uses controlled SQL queries, RAG context and LLM-based generation to answer business questions in natural language.

## Main Objective

The main objective is to demonstrate how a modern data platform can be transformed into an intelligent analytical assistant.

The project is not only a PySpark pipeline. It is a complete analytical architecture composed of:

- Data ingestion
- Data transformation
- Data quality treatment
- Analytical modeling
- PostgreSQL serving layer
- FastAPI endpoints
- AI agent interface
- Retrieval-Augmented Generation
- Executive-level responses

## Business Scenario

The simulated business scenario is a retail sales analytics environment. The company has customers, orders, product categories, states and revenue metrics. The goal is to process raw transactional data and generate business-ready KPIs.

The AI agent helps users answer questions such as:

- Which state generated the highest revenue?
- Which product category performed best?
- What is the monthly revenue trend?
- Which customers generated the most revenue?
- Generate an executive summary based on the Gold layer.

## Technical Stack

The project uses:

- Python
- PySpark
- Parquet
- PostgreSQL
- SQLAlchemy
- FastAPI
- Streamlit
- LangChain-compatible architecture
- RAG
- HyDE strategy
- Local LLM through Ollama

## Portfolio Positioning

This project is designed to demonstrate professional skills related to:

- Data Engineering
- Analytics Engineering
- Lakehouse architecture
- Medallion Architecture
- PySpark transformation pipelines
- SQL serving layers
- API-based data access
- AI Agents for analytics
- RAG and business context retrieval