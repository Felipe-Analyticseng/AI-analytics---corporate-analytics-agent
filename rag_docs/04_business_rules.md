# Business Rules

This document describes the business rules applied in the PySpark Lakehouse pipeline.

## Completed Orders Rule

Only orders with status equal to completed are considered for Gold layer revenue calculations.

Orders with status cancelled or pending are not included in revenue KPIs.

This rule ensures that the Gold layer represents realized revenue only.

## Revenue Rule

Revenue is calculated using the amount column from completed orders.

The total revenue metric is calculated as:

total_revenue = sum(amount)

The amount field is cast to decimal with two decimal places in the Silver layer.

## Order Volume Rule

Order volume is calculated by counting completed order IDs.

The total orders metric is calculated as:

total_orders = count(order_id)

## Customer-State Rule

Revenue by state is based on the customer state, not on delivery state or transaction location.

The orders dataset is joined with the customers dataset using customer_id.

## Category Rule

Revenue by category is based on the category field from the orders dataset.

Categories are standardized in the Silver layer using text normalization.

## Deduplication Rule

The pipeline removes duplicate records by primary business keys:

- customers are deduplicated by customer_id
- orders are deduplicated by order_id

## Invalid Records Rule

The Silver layer filters invalid records before analytical aggregation.

Invalid orders include records with:

- null order_id
- null customer_id
- null order_date
- null amount
- amount lower than or equal to zero

Invalid customers include records with:

- null customer_id
- null customer_name
- null state

## Traceability Rule

Bronze and Silver layers preserve technical metadata whenever possible.

Important metadata fields include:

- ingestion_timestamp
- source_file
- source_system
- silver_processed_at
- gold_processed_at

These fields help with auditability and troubleshooting.