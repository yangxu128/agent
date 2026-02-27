from typing import Dict, Type, Optional
from agents.base import BaseAgent
from agents.presets.assistant import AssistantAgent
from agents.presets.translator import TranslatorAgent
from agents.presets.programmer import ProgrammerAgent
from agents.presets.writer import WriterAgent
from agents.presets.teacher import TeacherAgent


PRESET_AGENT_CLASSES: Dict[str, Type[BaseAgent]] = {
    "assistant": AssistantAgent,
    "translator": TranslatorAgent,
    "programmer": ProgrammerAgent,
    "writer": WriterAgent,
    "teacher": TeacherAgent,
}


class AgentFactory:
    _instances: Dict[str, BaseAgent] = {}
    
    @classmethod
    def get_preset_agent(cls, agent_name: str) -> Optional[BaseAgent]:
        agent_key = agent_name.lower()
        
        if agent_key in cls._instances:
            return cls._instances[agent_key]
        
        agent_class = PRESET_AGENT_CLASSES.get(agent_key)
        if agent_class:
            agent = agent_class()
            cls._instances[agent_key] = agent
            return agent
        
        return None
    
    @classmethod
    def create_custom_agent(
        cls,
        name: str,
        system_prompt: str,
        temperature: float = 0.7,
        model: Optional[str] = None
    ) -> BaseAgent:
        return BaseAgent(
            name=name,
            system_prompt=system_prompt,
            temperature=temperature,
            model=model
        )
    
    @classmethod
    def create_agent_from_config(cls, config: dict) -> BaseAgent:
        name = config.get("name", "Custom Agent")
        system_prompt = config.get("system_prompt", "You are a helpful assistant.")
        temperature = config.get("temperature", 0.7)
        model = config.get("model")
        
        preset_agent = cls.get_preset_agent(name)
        if preset_agent:
            return preset_agent
        
        return cls.create_custom_agent(
            name=name,
            system_prompt=system_prompt,
            temperature=temperature,
            model=model
        )
