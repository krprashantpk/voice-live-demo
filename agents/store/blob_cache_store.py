from typing import Optional, List, Dict, Any
import json
import logging
from semantic_kernel.contents.chat_message_content import ChatMessageContent
from .session_store import SessionStore
from ..utilities.azure_storage_client import AzureStorageClient

logger = logging.getLogger(__name__)

class BlobSessionStore(SessionStore):
    def __init__(self, account_name: str, container_name: str):
        """Initialize with storage account and container.

        Stores cache entries as newline-delimited JSON (JSON Lines)
        inside an append blob whose name is the provided key.
        """
        self._client = AzureStorageClient(account_name, container_name)

    async def get_async(self, key: str) -> Optional[List[ChatMessageContent]]:
        data = await self._client.download_blob_async(key)
        if not data:
            return []

        text = data.decode("utf-8")
        lines = [ln for ln in text.splitlines() if ln.strip()]
        result: List[ChatMessageContent] = [ChatMessageContent.model_validate_json(ln) for ln in lines]
        return result

    async def delete_async(self, key: str) -> None:
        await self._client.delete_async(key)

    async def append_async(self, key: str, item: ChatMessageContent) -> None:
        payload = (ChatMessageContent.model_dump_json(item) + "\n").encode("utf-8")
        await self._client.append_to_blob_async(key, payload)