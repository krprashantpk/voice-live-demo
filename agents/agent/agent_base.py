from abc import ABC, abstractmethod
import asyncio
from pydantic import BaseModel
from semantic_kernel.functions import kernel_function
from semantic_kernel import Kernel
from typing import Annotated, List, override
from semantic_kernel.agents import ChatCompletionAgent,ChatHistoryAgentThread
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion,AzureTextEmbedding
from semantic_kernel.contents.chat_message_content import ChatMessageContent
from plugins.plugin_base import IPlugin
from plugins.time_plugin import TimePlugin

class SemanticKernelBuilder:
    """Builder for creating and configuring a semantic Kernel instance.

    Usage:
        builder = SemanticKernelBuilder()
        kernel = builder.add_chat_completions().build()
    """

    def __init__(self):
        self._kernel = Kernel()
        self._kernel.add_service(AzureChatCompletion())
        self._kernel.add_service(AzureTextEmbedding())

    def add_plugin(self, plugin:IPlugin) -> 'SemanticKernelBuilder':
        """Add a chat completion service to the Kernel."""
        self._kernel.add_plugin(plugin=plugin, plugin_name=plugin.get_name())
        return self

    def build(self) -> Kernel:
        """Return the configured Kernel instance."""
        return self._kernel


