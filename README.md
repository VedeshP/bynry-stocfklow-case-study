# StockFlow - Inventory Management System (Case Study)

This repository contains the technical implementation and design decisions for the StockFlow B2B SaaS case study.

## Structure
* `docs/CASE_STUDY_ANSWERS.md`: Contains detailed written answers for Part 1, Part 2, and Part 3, including design schemas, assumptions, and edge case handling.
* `app/routes.py`: Contains the refactored `POST /api/products` endpoint and the new `GET /api/companies/{id}/alerts/low-stock` endpoint.
* `app/models.py`: Contains dummy SQLAlchemy ORM representation of the database schema designed in Part 2.

## Key Highlights
* **Robust Error Handling:** API endpoints include data validation, `try/except` blocks, and safe database rollbacks.
* **Scalable Database Design:** Includes proper relationships, decimal precision for currency, and an audit ledger (`inventory_transactions`) to track stock movements.
* **Performance Considerations:** Addressed the N+1 query problem in the low-stock alert endpoint by utilizing SQL Joins.