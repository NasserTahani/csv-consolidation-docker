import os
from util.log_util import AppLogger
logger = AppLogger.get_logger(log_file='./logs/app.log')
from csv_normalization import normalize_files, concat_dataFrames
from snowflake_loader import Snowflake
from util.azure_util import AzureUtil


if __name__ == "__main__":

    # store csv files from azure to local
    azure_util = AzureUtil(os.environ.get('azure_connection_string'),
                           os.environ.get('azure_container_name'),
                           os.path.join(os.environ.get('azure_parquet_folder'), os.environ.get('azure_parquet_file')))
    azure_util.read_files_in_blob(os.environ.get('azure_csv_folder'), os.environ.get('app_csv_folder'))

    # consolidate csv files
    df_list = normalize_files(os.environ.get('app_csv_folder'), os.environ.get('app_schema_mapping'))
    concat_dataFrames(df_list, os.environ.get('app_parquet_folder'), os.environ.get('app_parquet_file'))
    azure_util.write_to_blob(os.environ.get('app_parquet_folder'), os.environ.get('app_parquet_file'))

    # load to snowflake
    snowflake = Snowflake(os.environ.get('snowflake_account'), os.environ.get('snowflake_user'),
                          os.environ.get('snowflake_password'), os.environ.get('snowflake_role'),
                          os.environ.get('snowflake_warehouse'), os.environ.get('snowflake_database'),
                          os.environ.get('snowflake_schema'))
    snowflake.init_env(os.environ.get('snowflake_storage_integration'))
    snowflake.create_format(os.environ.get('snowflake_file_format'))
    snowflake.create_stage(os.environ.get('snowflake_stage'), os.environ.get('snowflake_storage_integration'),
                           os.environ.get('azure_blob_url'), os.environ.get('snowflake_file_format'))
    snowflake.create_target_table(os.environ.get('snowflake_stage_file'), os.environ.get('snowflake_target_table'), os.environ.get('snowflake_file_format'))
    snowflake.load_into_target_table(os.environ.get('snowflake_stage_file'), os.environ.get('snowflake_target_table'), os.environ.get('snowflake_file_format'))
    snowflake.close_connection()
