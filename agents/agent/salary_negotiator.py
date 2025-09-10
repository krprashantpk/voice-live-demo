from semantic_kernel.contents.chat_message_content import ChatMessageContent
from store.session_store import SessionStore
from semantic_kernel.agents import Agent, AgentResponseItem,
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
from semantic_kernel.functions.kernel_arguments import KernelArguments
from semantic_kernel.connectors.ai.open_ai import AzureChatPromptExecutionSettings

from utilities.prompt_reader import PromptReader

class SalaryNegotiatorAgent:
    def __init__(self, cache:SessionStore, kernel:Kernel):
        self.__cache = cache
        self.__agent = ChatCompletionAgent(
            description="An agent that negotiate salary with job applicants effectively and professionally.",
            kernel=kernel,
            arguments=KernelArguments(settings=AzureChatPromptExecutionSettings(
                temperature=0.7
            )),
            instructions=PromptReader.get("salary_negotiator")
        )

    async def execute(self,session_id:str, input_text: str) -> str:
        await self.__cache.append_async(session_id, ChatMessageContent(role="user", content=input_text))
        messages  = await self.__cache.get_async(session_id)
        response : AgentResponseItem[ChatMessageContent] = await self.__agent.invoke(messages)
        await self.__cache.append_async(session_id, response.message)
        return response.message.content