import os
from azure.storage.blob import BlobServiceClient

class PromptReader:
    _cache = {}

    @staticmethod
    def get(agent_name: str) -> str:
        if agent_name in PromptReader._cache:
            return PromptReader._cache[agent_name]

        connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
        container_name = os.getenv("AZURE_STORAGE_CONTAINER_NAME")

        if not connection_string or not container_name:
            raise ValueError("Azure Storage connection string or container name is not set in environment variables.")

        blob_service_client = BlobServiceClient.from_connection_string(connection_string)
        blob_client = blob_service_client.get_blob_client(container=container_name, blob=agent_name)

        try:
            blob_data = blob_client.download_blob().readall()
            content = blob_data.decode('utf-8')
            PromptReader._cache[agent_name] = content
            return content
        except Exception as e:
            raise RuntimeError(f"Failed to retrieve blob for agent '{agent_name}': {e}")