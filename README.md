# Containerized ELT Pipeline with PostgreSQL and Python

This project demonstrates a simple ELT pipeline for a data engineering portfolio. It uses Docker Compose to orchestrate two PostgreSQL databases and a Python-based ELT service that copies data from a source database into a destination database.

The project is intentionally small and focused:

- A source PostgreSQL database is initialized with sample relational data
- A destination PostgreSQL database starts empty
- A Python container waits for both databases to become healthy
- The ELT process extracts data from the source with `pg_dump`
- The data is loaded into the destination with `psql`

## Project Goal

The goal of this project is to show the core mechanics of an ELT workflow in a reproducible local environment:

- containerized services
- database initialization
- service dependency management
- health checks
- automated data movement between systems

This project is a good portfolio example because it shows practical orchestration, SQL, Docker, and Python working together in one pipeline.

## Architecture

The pipeline contains three services:

1. `source_postgres`
   Initializes a PostgreSQL database named `source_db` using [`source_db_init/init.sql`](/d:/Learning,%20Practice/Data%20Engineer/practice/elt/source_db_init/init.sql).

2. `destination_postgres`
   Starts a clean PostgreSQL database named `destination_db`.

3. `elt_script`
   Runs the Python ELT logic from [`elt/elt_script.py`](/d:/Learning,%20Practice/Data%20Engineer/practice/elt/elt/elt_script.py). It waits for both databases, dumps the source database, and loads the dump into the destination database.

## Tech Stack

- Python 3.9
- PostgreSQL 17
- Docker
- Docker Compose
- SQL

## Project Structure

```text
.
|-- docker-compose.yaml
|-- README.md
|-- elt
|   |-- Dockerfile
|   `-- elt_script.py
`-- source_db_init
    `-- init.sql
```

## Data Model

The source database is seeded with sample data for:

- `users`
- `films`
- `film_category`
- `actors`
- `film_actors`

These tables create a small relational dataset that is useful for demonstrating joins, foreign keys, and end-to-end movement of structured data.

## How It Works

1. Docker Compose starts both PostgreSQL containers.
2. The source database is initialized with SQL from `init.sql`.
3. Health checks ensure both databases are ready before the ELT job starts.
4. The Python ELT container runs `pg_dump` against `source_db`.
5. The dump is loaded into `destination_db` using `psql`.
6. The destination database ends up with the same tables and data as the source database.

## How to Run

Make sure Docker Desktop is running, then from the project root execute:

```powershell
docker compose up --build
```

To run in detached mode:

```powershell
docker compose up --build -d
```

## How to Verify

Connect to the destination database:

```powershell
docker exec -it elt-destination_postgres-1 psql -U postgres -d destination_db
```

List tables:

```sql
\dt
```

You should see:

- `actors`
- `film_actors`
- `film_category`
- `films`
- `users`

You can also query the source database:

```powershell
docker exec -it elt-source_postgres-1 psql -U postgres -d source_db
```

## Key Engineering Decisions

- PostgreSQL images are pinned to version 17 to avoid client/server version mismatches during `pg_dump`
- Docker Compose health checks are used so the ELT job runs only after both databases are ready
- The ELT logic is containerized to keep the workflow reproducible across machines
- SQL seed data is separated from orchestration logic for clarity and maintainability

## What This Project Demonstrates

- Building a repeatable local data pipeline
- Orchestrating multi-container workflows with Docker Compose
- Loading relational seed data into PostgreSQL
- Automating database-to-database transfer
- Handling startup ordering and service readiness
- Debugging real integration issues such as YAML errors and version mismatches

## Possible Next Improvements

- Replace full-database copy with table-level transformations
- Add logging and structured error handling
- Add a scheduler such as Airflow or Prefect
- Add tests for the ELT script
- Add row-count validation between source and destination
- Load data into a warehouse-style schema instead of copying the entire database

## Portfolio Summary

This project shows a clean, practical foundation for data engineering work. It is small enough to understand quickly, but it still demonstrates important real-world skills:

- Docker-based orchestration
- PostgreSQL administration basics
- Python automation
- SQL-based data initialization
- operational reliability through health checks and version control

For a portfolio, this works well as a starter project that proves you can build and troubleshoot an end-to-end data movement pipeline locally.

Reference: This project was built with inspiration from Justin B. Chau's `custom-elt-project` and the related freeCodeCamp tutorial.
