# Medallion Architecture

The project follows the Medallion Architecture pattern, organizing data into Bronze, Silver and Gold layers.

This architecture is commonly used in modern Lakehouse environments to progressively improve data quality, traceability and business usability.

## Bronze Layer

The Bronze layer stores raw data as close as possible to the original source.

In this project, the Bronze layer receives CSV files from the raw data folder and writes them as Parquet files.

The Bronze layer adds technical metadata for traceability:

- ingestion_timestamp
- source_file
- source_system

The Bronze layer should not contain complex business rules. Its main purpose is ingestion, auditability and source preservation.

## Silver Layer

The Silver layer contains cleaned, typed and standardized data.

In this project, the Silver layer applies:

- Type casting
- Date conversion
- Timestamp conversion
- Text standardization
- Status normalization
- Category normalization
- Duplicate removal
- Null filtering
- Invalid amount filtering

The Silver layer is the trusted analytical base for downstream aggregations.

## Gold Layer

The Gold layer contains business-ready analytical tables.

In this project, the Gold layer generates aggregated datasets for executive and analytical consumption.

The Gold tables include:

- sales_by_state
- sales_by_category
- monthly_revenue
- customer_revenue

The Gold layer is designed to answer business questions directly and can be consumed by dashboards, APIs, reports or AI agents.

## Serving Layer

After being created by PySpark, the Gold tables are loaded into PostgreSQL.

PostgreSQL acts as the serving layer. This allows the analytical data to be consumed by FastAPI endpoints and by the Corporate Analytics Agent.

## AI Consumption Layer

The Corporate Analytics Agent consumes the trusted Gold data and combines it with RAG documentation to generate executive responses.

The agent should always prioritize structured data from PostgreSQL and use RAG documents to explain business meaning, assumptions and methodology.