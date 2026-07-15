"""Utilitaire d'exécution partagé pour lancer un agent ADK et récupérer sa réponse texte."""

import asyncio
import uuid

from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.genai import types

APP_NAME = "orchestration_ia"


def run_agent(agent: Agent, prompt: str) -> str:
    """Exécute un agent ADK de façon synchrone avec un message utilisateur unique.

    Args:
        agent: L'agent ADK à exécuter.
        prompt: Le message utilisateur envoyé à l'agent.

    Returns:
        Le texte final produit par l'agent.
    """
    return asyncio.run(_run_agent_async(agent, prompt))


async def _run_agent_async(agent: Agent, prompt: str) -> str:
    runner = InMemoryRunner(agent=agent, app_name=APP_NAME)
    user_id = "student"
    session = await runner.session_service.create_session(
        app_name=APP_NAME, user_id=user_id, session_id=str(uuid.uuid4())
    )

    content = types.Content(role="user", parts=[types.Part(text=prompt)])
    final_text = ""

    async for event in runner.run_async(
        user_id=user_id, session_id=session.id, new_message=content
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    final_text += part.text

    return final_text.strip()
