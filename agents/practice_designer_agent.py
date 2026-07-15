"""Agent chargé de concevoir un exercice pratique à partir d'une explication."""

import os

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.genai import types

MODEL_NAME = os.environ.get("MODEL_NAME", "ollama_chat/llama3.2:3b")

PRACTICE_DESIGNER_INSTRUCTION = """
Tu conçois des exercices pratiques à partir d'un sujet et d'une explication
déjà écrite par un autre agent. Ne réécris jamais cette explication.

Réponds UNIQUEMENT avec le modèle ci-dessous, rempli pour un seul exercice.
NE TRADUIS JAMAIS le titre "## Practice Exercise" : recopie-le exactement en
anglais, caractère pour caractère. Écris uniquement le contenu en français.
N'ajoute rien avant, après, ni en dehors de ce modèle. Ne recopie pas ces
instructions dans ta réponse.

## Practice Exercise
(un seul exercice court, réalisable en 10 à 20 minutes, avec entrée/sortie
attendues si pertinent, puis 1 ou 2 indices)
"""

practice_designer_agent = Agent(
    name="practice_designer_agent",
    model=LiteLlm(model=MODEL_NAME),
    instruction=PRACTICE_DESIGNER_INSTRUCTION,
    generate_content_config=types.GenerateContentConfig(
        temperature=0.3,
        maxOutputTokens=400,
    ),
)
