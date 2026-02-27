from abc import ABC, abstractmethod
from typing import AsyncIterator, List, Optional
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, BaseMessage
from app.config import settings


class BaseAgent(ABC):
    def __init__(
        self,
        name: str,
        system_prompt: str,
        model: Optional[str] = None,
        temperature: float = 0.7
    ):
        self.name = name
        self.system_prompt = system_prompt
        self.model = model or settings.OPENAI_MODEL
        self.temperature = temperature
        self._llm = None
        self._chain = None
    
    @property
    def llm(self) -> ChatOpenAI:
        if self._llm is None:
            llm_kwargs = {
                "model": self.model,
                "temperature": self.temperature,
                "api_key": settings.OPENAI_API_KEY,
            }
            if settings.OPENAI_BASE_URL:
                llm_kwargs["base_url"] = settings.OPENAI_BASE_URL
            self._llm = ChatOpenAI(**llm_kwargs)
        return self._llm
    
    @property
    def chain(self):
        if self._chain is None:
            prompt = ChatPromptTemplate.from_messages([
                ("system", self.system_prompt),
                MessagesPlaceholder(variable_name="history"),
                ("human", "{input}")
            ])
            self._chain = prompt | self.llm | StrOutputParser()
        return self._chain
    
    def _format_history(self, history: List[dict]) -> List[BaseMessage]:
        messages = []
        for msg in history:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "user":
                messages.append(HumanMessage(content=content))
            elif role == "assistant":
                messages.append(AIMessage(content=content))
            elif role == "system":
                messages.append(SystemMessage(content=content))
        return messages
    
    async def stream(
        self,
        message: str,
        history: List[dict] = None
    ) -> AsyncIterator[str]:
        if history is None:
            history = []
        
        formatted_history = self._format_history(history)
        
        async for chunk in self.chain.astream({
            "input": message,
            "history": formatted_history
        }):
            yield chunk
    
    async def invoke(
        self,
        message: str,
        history: List[dict] = None
    ) -> str:
        if history is None:
            history = []
        
        formatted_history = self._format_history(history)
        
        response = await self.chain.ainvoke({
            "input": message,
            "history": formatted_history
        })
        return response
