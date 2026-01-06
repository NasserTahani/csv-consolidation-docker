import os.path
from azure.storage.blob import BlobClient, BlobServiceClient
from .log_util import AppLogger

logger = AppLogger.get_logger()


class AzureUtil:
    def __init__(self, connection_string: str, container_name: str, output_blob_name: str) -> None:
        blob_service_client = BlobServiceClient.from_connection_string(connection_string)
        self._blob_client = BlobClient.from_connection_string(connection_string, container_name, blob_name=output_blob_name)
        self._container_client = blob_service_client.get_container_client(container_name)

    def read_from_blob(self, blob_file_path: str) -> bytes:
        blob_client = self._container_client.get_blob_client(blob_file_path)
        byte_data = blob_client.download_blob().readall()
        logger.info(f'file is read from blob {blob_file_path}')
        return byte_data

    def read_files_in_blob(self, container_folder_name: str, output_path: str) -> None:
        for file in self._container_client.list_blobs(name_starts_with=container_folder_name):
            file_name = os.path.basename(file['name'])
            self.save_to_local(self.read_from_blob(file['name']), output_path, file_name)

    @staticmethod
    def save_to_local(byte_file: bytes, output_path: str, file_name: str):
        with open(f'{output_path}/{file_name}', 'wb') as f:
            f.write(byte_file)
            logger.info(f'file is written to local {output_path}/{file_name}')

    def write_to_blob(self, file_path, file_name):
        with open(os.path.join(file_path, file_name), "rb") as data:
            self._blob_client.upload_blob(data, overwrite=True)
            logger.info(f'file is written to blob {file_path}/{file_name}')


if __name__ == "__main__":

    azure_util = AzureUtil('connection_string', 'container_name', 'test')
    # azure_util.read_files_in_blob(container_folder_name, output_path)