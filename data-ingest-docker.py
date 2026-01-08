from airflow import DAG
from airflow.models import Variable
from airflow.providers.docker.decorators.docker import DockerOperator
from datetime import datetime

with DAG(
    dag_id='data-ingest',
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False
) as dag:
    
    run_container = DockerOperator(
        task_id='data-ingest-task',
        image='data-ingest',
        auto_remove='success',
        docker_url="unix://var/run/docker.sock",
        network_mode='bridge',
        environment={
            "app_csv_folder": Variable.get("app_csv_folder"),
            "app_parquet_file": Variable.get("app_parquet_file"),
            "app_parquet_folder": Variable.get("app_parquet_folder"),
            "app_schema_mapping": Variable.get("app_schema_mapping"),
            "azure_blob_url": Variable.get("azure_blob_url"),
            "azure_connection_string": Variable.get("azure_connection_string"),
            "azure_container_name": Variable.get("azure_container_name"),
            "azure_csv_folder": Variable.get("azure_csv_folder"),
            "azure_parquet_file": Variable.get("azure_parquet_file"),
            "azure_parquet_folder": Variable.get("azure_parquet_folder"),
            "REQUESTS_CA_BUNDLE": Variable.get("REQUESTS_CA_BUNDLE"),
            "snowflake_account": Variable.get("snowflake_account"),
            "snowflake_database": Variable.get("snowflake_database"),
            "snowflake_file_format": Variable.get("snowflake_file_format"),
            "snowflake_password": Variable.get("snowflake_password"),
            "snowflake_role": Variable.get("snowflake_role"),
            "snowflake_schema": Variable.get("snowflake_schema"),
            "snowflake_stage": Variable.get("snowflake_stage"),
            "snowflake_stage_file": Variable.get("snowflake_stage_file"),
            "snowflake_storage_integration": Variable.get("snowflake_storage_integration"),
            "snowflake_target_table": Variable.get("snowflake_target_table"),
            "snowflake_user": Variable.get("snowflake_user"),
            "snowflake_warehouse": Variable.get("snowflake_warehouse"),
            "SSL_CERT_FILE": Variable.get("SSL_CERT_FILE"),
    },
    )