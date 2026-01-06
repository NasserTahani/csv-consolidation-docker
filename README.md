# Containerized ETL Execution (Docker)

## Overview
This is a containerized end-to-end ETL pipeline to consolidate CSV files hosted in Azure, output to Parquet file and load it to Snowflake. 

## Objectives

- Run the full ETL pipeline inside a Docker container
- Remove dependency on local Python environments
- Treat object storage as the system boundary
- Externalize all configuration and credentials
- Prepare the pipeline for orchestration (Airflow, Kubernetes)

## Execution Model

    Azure Blob Storage (CSV)
            ↓
    Docker Container (Python ETL)
            ↓
    Azure Blob Storage (Parquet)
            ↓
    Snowflake (Staging Tables)


## Design Decisions
- Both input (CSV) and output (Parquet) live in Azure Blob Storage
- All configuration is provided via environment variables
- Secrets are injected at runtime, not stored in code
- The container is stateless
- Logs are intended to be captured by the runtime environment

## Runtime Flow (Inside the Container)
1. Read CSV files from Azure Blob Storage
2. Normalize and consolidate data using Python
3. Write normalized Parquet to Azure Blob Storage
4. Load Parquet data into Snowflake staging tables
5. Exit cleanly

## How to run
- Create database and schema in snowflake
- Copy CSV files to Azure Blob Storage
- Set parameters' value in .env-template
- Rename .env-template to .env
- Build the docker image
- Run the container