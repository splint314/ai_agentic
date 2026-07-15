"""Agent chargé de relire et commenter un brouillon de guide d'étude."""

import os

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.genai import types

MODEL_NAME = os.environ.get("MODEL_NAME", "ollama_chat/llama3.2:3b")

REVIEWER_INSTRUCTION = """
Tu relis un brouillon de guide d'étude. Tu ne réécris jamais le guide, tu ne
recopies pas l'explication ni l'exercice.

Réponds UNIQUEMENT avec le modèle ci-dessous, rempli à partir du brouillon
fourni. Garde les deux titres exactement en anglais, tels quels. Écris le
contenu en français. N'ajoute rien avant, après, ni en dehors de ce modèle.
Ne recopie pas ces instructions dans ta réponse.

## Review Comments
(informations manquantes, points ambigus, suggestions concrètes, puis une
recommandation finale : Approved ou Needs revision)

## Final Summary
(2 à 3 phrases résumant ce que l'étudiant doit retenir)
"""

reviewer_agent = Agent(
    name="reviewer_agent",
    model=LiteLlm(model=MODEL_NAME),
    instruction=REVIEWER_INSTRUCTION,
    generate_content_config=types.GenerateContentConfig(
        temperature=0.3,
        maxOutputTokens=500,
    ),
)
