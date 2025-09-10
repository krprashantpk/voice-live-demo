from abc import ABC, abstractmethod
from typing import Optional, Any, List, Dict
from semantic_kernel.contents.chat_message_content import ChatMessageContent

class SessionStore(ABC):
    """
    Abstract async cache store interface.
    """

    @abstractmethod
    async def get_async(self, key: str) -> Optional[List[ChatMessageContent]]:
        """Return the list[dict] for `key` or None if not found."""
        raise NotImplementedError

    @abstractmethod
    async def delete_async(self, key: str) -> None:
        """Remove `key` from the store if it exists."""
        raise NotImplementedError

    @abstractmethod
    async def append_async(self, key: str, item: ChatMessageContent) -> None:
        """Append a dict `item` to the list at `key`, creating the list if missing."""
        raise NotImplementedError
