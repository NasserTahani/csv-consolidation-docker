from snowflake.snowpark import Session
from util.log_util import AppLogger

logger = AppLogger.get_logger()


class Snowflake:

    def __init__(self, account, user, password, role, warehouse, database, schema):
        self._config = {
            "account": account,
            "user": user,
            "password": password,
            "role": role,
            "warehouse": warehouse,
            "database": database,
            "schema": schema
        }
        self._session = Session.builder.configs(self._config).create()

    def close_connection(self):
        if self._session:
            self._session.close()

    def execute_query(self, sql):
        logger.info(f'{self._session.sql(sql).collect()[0][0]}')

    def init_env(self, store_integration):
        role = self._config["role"]
        database = self._config["database"]
        schema = self._config["schema"]

        self.execute_query(f'USE ROLE {role};')
        self.execute_query(f'USE DATABASE {database};')
        self.execute_query(f'USE SCHEMA {schema};')
        self.execute_query(f'GRANT CREATE STAGE ON SCHEMA {database}.{schema} TO ROLE {role};')
        self.execute_query(f'GRANT CREATE TABLE ON SCHEMA {database}.{schema} TO ROLE {role};')
        self.execute_query(f'GRANT CREATE FILE FORMAT ON SCHEMA {database}.{schema} TO ROLE {role};')
        self.execute_query(f'GRANT USAGE ON INTEGRATION {store_integration} TO ROLE {role};')

    def create_format(self, file_format):
        sql = f'''
            CREATE FILE FORMAT IF NOT EXISTS {file_format}
                TYPE = parquet;
        '''
        self.execute_query(sql)
        logger.info(f'Set initial env in Snowflake')

    def create_stage(self, stage_name, storage_integration, azure_blob_url, file_format):
        self.execute_query('USE ROLE SYSADMIN;')
        sql = f'''
            CREATE OR REPLACE STAGE {stage_name}
            STORAGE_INTEGRATION = {storage_integration}
            URL = "{azure_blob_url}"
            FILE_FORMAT = "{file_format}";
        '''
        self.execute_query(sql)

    def create_target_table(self, staged_parquet, table_name, file_format):
        """
        Create table from parquet schema using snowflake infer_schema
        """
        create_sql = f'''
                    CREATE TABLE IF NOT EXISTS {table_name}
                    USING TEMPLATE (
                      SELECT ARRAY_AGG(OBJECT_CONSTRUCT(*))
                      FROM TABLE(
                        INFER_SCHEMA(
                          LOCATION => '@{staged_parquet}',
                          FILE_FORMAT => '{file_format}'
                        )
                      )
                    );
                '''
        # logger.info(create_sql)
        self.execute_query(create_sql)

    def load_into_target_table(self, staged_parquet, table_name, file_format):
        """
        Use match_by_col_name to copy from parquet to the table instead of explicitly casting each column from $1
        """
        sql = f"""
                COPY INTO {table_name}
                FROM @{staged_parquet}
                FILE_FORMAT = '{file_format}'
                MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE;
            """
        self.execute_query(sql)