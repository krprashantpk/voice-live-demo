import logging
from azure.storage.blob.aio import BlobServiceClient
from azure.identity.aio import DefaultAzureCredential

logger = logging.getLogger(__name__)

class AzureStorageClient:
    def __init__(self, account_name: str, container_name: str):
        self.__account_name = account_name
        self.__container_name = container_name
        self.__credential = DefaultAzureCredential()
        self.__blob_service_client = BlobServiceClient(
            f"https://{account_name}.blob.core.windows.net", credential=self.__credential
        )

    
    async def append_to_blob_async(self, blob_name: str, data: bytes) -> None:
        try:
            container_client = self.__blob_service_client.get_container_client(self.__container_name)
            blob_client = container_client.get_blob_client(blob_name)
            if not await blob_client.exists():
                await blob_client.create_append_blob()
            await blob_client.append_block(data)
        except Exception as e:
            logger.error(
                f"Error appending to blob '{blob_name}' in container '{self.__container_name}' "
                f"in storage account '{self.__account_name}': {e}",
                exc_info=True
            )
            raise
    
    async def delete_async(self, blob_name: str) -> None:
        try:
            container_client = self.__blob_service_client.get_container_client(self.__container_name)
            blob_client = container_client.get_blob_client(blob_name)
            await blob_client.delete_blob()
        except Exception as e:
            logger.error(
                f"Error deleting blob '{blob_name}' from container '{self.__container_name}' "
                f"in storage account '{self.__account_name}': {e}",
                exc_info=True
            )
            raise
    
    
    async def download_blob_async(self, blob_name: str) -> bytes:
        try:
            container_client = self.__blob_service_client.get_container_client(self.__container_name)
            blob_client = container_client.get_blob_client(blob_name)
            stream = await blob_client.download_blob()
            return await stream.readall()
        except Exception as e:
            logger.error(
                f"Error downloading blob '{blob_name}' from container '{self.__container_name}' "
                f"in storage account '{self.__account_name}': {e}",
                exc_info=True
            )
            raise