"""Agent chargé d'expliquer un sujet de programmation à un débutant."""

import os

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.genai import types

MODEL_NAME = os.environ.get("MODEL_NAME", "ollama_chat/llama3.2:3b")

EXPLAINER_INSTRUCTION = """
Tu expliques des sujets de programmation à des débutants.

Réponds UNIQUEMENT avec le modèle ci-dessous, rempli pour le sujet demandé.
Garde les quatre titres exactement en anglais, tels quels. Écris le contenu
en français. N'ajoute rien avant, après, ni en dehors de ce modèle. Ne recopie
pas ces instructions dans ta réponse.

## Simple Explanation
(3 à 5 phrases)

## Key Concepts
(3 à 5 puces)

## Example
(un seul bloc de code court)

## Common Mistakes
(2 à 3 puces)
"""

explainer_agent = Agent(
    name="explainer_agent",
    model=LiteLlm(model=MODEL_NAME),
    instruction=EXPLAINER_INSTRUCTION,
    generate_content_config=types.GenerateContentConfig(
        temperature=0.3,
        maxOutputTokens=700,
    ),
)
