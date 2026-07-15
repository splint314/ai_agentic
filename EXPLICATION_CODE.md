# Explication du code — orchestration_ia

Ce document explique comment le code fonctionne, fichier par fichier, et
comment les pièces s'assemblent pour produire le guide d'étude final.

## Vue d'ensemble

```
Sujet (utilisateur)
   │
   ▼
main.py
   │
   ├─► agents/explainer_agent.py        (via agents/agent_executor.py)
   │        → "## Simple Explanation / Key Concepts / Example / Common Mistakes"
   │
   ├─► agents/practice_designer_agent.py
   │        → "## Practice Exercise"
   │
   ├─► assemblage du brouillon (déterministe, dans main.py)
   │
   ├─► agents/reviewer_agent.py
   │        → "## Review Comments / Final Summary"
   │
   ├─► assemble_final_markdown() + force_canonical_headings()  (main.py)
   │
   ├─► tools/validation.py   → validate_required_sections()
   │
   └─► tools/file_writer.py  → save_markdown_file() → output/study_guide.md
```

Trois agents génèrent du texte (la partie "flexible", confiée au modèle),
deux outils font des opérations 100% déterministes (écrire un fichier,
vérifier une structure). `main.py` orchestre l'ensemble dans l'ordre.

---

## `agents/agent_executor.py` — le moteur d'exécution partagé

C'est le seul fichier qui parle directement à l'API interne d'ADK (`Runner`,
`Session`). Les trois agents l'utilisent tous via une seule fonction :

```python
def run_agent(agent: Agent, prompt: str) -> str:
    return asyncio.run(_run_agent_async(agent, prompt))
```

`run_agent` est **synchrone** en apparence (facile à appeler depuis
`main.py`), mais ADK fonctionne en interne de façon asynchrone. La fonction
cachée `_run_agent_async` fait le vrai travail :

1. Crée un `InMemoryRunner` : un exécuteur qui garde tout en mémoire (pas de
   base de données), pratique pour un script simple comme celui-ci.
2. Crée une **session** (`create_session`) : ADK a besoin d'un contexte de
   conversation, même pour un seul message.
3. Enveloppe le prompt texte dans un objet `types.Content` (le format
   attendu par ADK/Gemini-style API).
4. Boucle sur `runner.run_async(...)`, qui produit des **événements** au fur
   et à mesure que l'agent "pense" et répond. On concatène le texte de
   chaque morceau de réponse (`event.content.parts[*].text`) pour obtenir la
   réponse finale complète.

Pourquoi un seul fichier partagé plutôt que dupliquer cette logique dans
chaque agent ? Parce que la façon d'exécuter un agent ADK n'a rien à voir
avec ce que fait l'agent (son rôle, son prompt) — c'est une responsabilité
différente, donc un fichier différent.

---

## Les trois agents (`agents/*_agent.py`)

Chaque fichier suit exactement le même schéma :

```python
MODEL_NAME = os.environ.get("MODEL_NAME", "ollama_chat/llama3.2:3b")

INSTRUCTION = """ ... gabarit Markdown à remplir ... """

mon_agent = Agent(
    name="...",
    model=LiteLlm(model=MODEL_NAME),   # connecteur vers Ollama
    instruction=INSTRUCTION,
    generate_content_config=types.GenerateContentConfig(
        temperature=0.3,
        maxOutputTokens=...,
    ),
)
```

Points clés :

- **`LiteLlm(model=MODEL_NAME)`** : c'est la pièce qui traduit les appels
  ADK vers l'API HTTP d'Ollama. `MODEL_NAME` doit être préfixé par
  `ollama_chat/` (ex: `ollama_chat/llama3.2:3b`) — c'est une convention de
  LiteLLM pour savoir quel "provider" utiliser.
- **`instruction`** : joue le rôle de prompt système. C'est ce qui définit
  la personnalité et la tâche de l'agent. Ici, l'instruction n'est pas
  juste une consigne en langage naturel : c'est un **gabarit Markdown
  concret** que le modèle doit recopier et compléter (ex: `## Simple
  Explanation` suivi d'une indication entre parenthèses). Cette approche
  "remplis le trou" fonctionne beaucoup mieux qu'une consigne abstraite avec
  un petit modèle local, qui suit mal les instructions complexes.
- **`generate_content_config`** : réduit la température (0.3, donc peu
  aléatoire) et limite `maxOutputTokens` pour éviter que le modèle ne parte
  dans de longues digressions ou répète plusieurs fois le même contenu (un
  problème observé avec `llama3.2:1b`, corrigé en partie par ce réglage et
  le passage à `llama3.2:3b`).

### Répartition des rôles

| Agent | Entrée | Sortie | Ne fait PAS |
|---|---|---|---|
| `explainer_agent` | le sujet | explication + concepts clés + exemple + erreurs fréquentes | ne conçoit pas d'exercice |
| `practice_designer_agent` | sujet + explication déjà générée | un exercice pratique | ne réécrit pas l'explication |
| `reviewer_agent` | le brouillon complet (explication + exercice) | commentaires de relecture + résumé final | ne régénère pas le guide entier |

Cette séparation évite qu'un seul agent essaie de tout faire (et donc
produise un texte incohérent ou redondant).

---

## `tools/file_writer.py` — sauvegarde déterministe

```python
def save_markdown_file(file_path: str, content: str) -> str:
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return f"Fichier sauvegardé avec succès : {path.resolve()}"
```

Rien à voir avec l'IA ici : c'est une fonction Python classique. Elle :

1. Convertit le chemin donné en objet `Path`.
2. Crée le dossier parent s'il n'existe pas encore (`output/` par exemple).
3. Écrit le contenu, puis retourne un message de confirmation avec le
   chemin absolu.
4. Si l'écriture échoue (permissions, disque plein...), l'erreur `OSError`
   est ré-levée avec un message plus explicite.

Ce fichier est volontairement indépendant d'ADK : on peut le tester et
l'utiliser sans jamais lancer un agent.

---

## `tools/validation.py` — contrôle de structure déterministe

```python
REQUIRED_SECTIONS = [
    "Topic", "Simple Explanation", "Key Concepts", "Example",
    "Practice Exercise", "Common Mistakes", "Review Comments", "Final Summary",
]

def validate_required_sections(markdown: str) -> dict:
    ...
```

Logique :

- **"Topic"** est un cas particulier : ce n'est pas un titre littéral dans
  le document (le vrai titre est `# Python decorators`, pas `# Topic`). La
  fonction vérifie donc juste qu'il existe **une ligne de niveau 1** (`# `,
  pas `## `) quelque part — peu importe son contenu.
- Pour les 7 autres sections, elle cherche une ligne qui commence
  précisément par `## <nom de la section>` (en minuscule, comparaison
  insensible à la casse).
- Le résultat est un dictionnaire `{"is_valid": bool, "missing_sections":
  [...]}`, utilisé par `main.py` pour afficher un avertissement si des
  sections manquent.

Ce fichier ne "comprend" jamais le sens du texte : il fait uniquement de la
recherche de motifs textuels. C'est volontaire — la validation sémantique
serait beaucoup plus complexe et fragile.

---

## `main.py` — l'orchestrateur

C'est le chef d'orchestre. Il ne contient aucune logique métier profonde :
il appelle les agents et les outils dans le bon ordre, avec de la gestion
d'erreurs autour des points de défaillance connus.

### 1. `load_configuration()`
Charge `.env` (via `python-dotenv`) et vérifie que `OLLAMA_API_BASE` et
`MODEL_NAME` sont bien définis. Sinon, lève une `EnvironmentError` avec un
message clair.

### 2. `check_ollama_available()`
Fait une requête HTTP vers `<OLLAMA_API_BASE>/api/version` pour vérifier
qu'Ollama tourne réellement, **avant** de lancer les agents. Cela évite un
échec confus plus tard, en plein milieu du pipeline.

### 3. `get_topic()`
Récupère le sujet soit depuis les arguments de la ligne de commande
(`python3 main.py "Python decorators"`), soit via une saisie interactive.
Refuse une chaîne vide.

### 4. `force_canonical_headings()` — la partie la plus subtile

```python
def force_canonical_headings(text: str, canonical_headings: list) -> str:
    lines = text.strip().splitlines()
    heading_index = 0
    for i, line in enumerate(lines):
        if line.strip().startswith("#") and heading_index < len(canonical_headings):
            lines[i] = canonical_headings[heading_index]
            heading_index += 1
    return "\n".join(lines)
```

**Pourquoi cette fonction existe** : le petit modèle local, même avec des
consignes strictes, traduisait parfois les titres Markdown en français
(ex: `## Practice Exercise` devenait `## Exercice Pratique`), ce qui cassait
la validation automatique. Plutôt que de multiplier les instructions dans le
prompt (ce qui rendait le modèle encore plus instable, avec des répétitions
et des fuites d'instructions dans la réponse), le choix a été de **garder le
contenu généré par le modèle mais d'imposer les titres attendus côté
code**, en se basant uniquement sur leur **position** dans le texte (le
1ᵉʳ titre rencontré devient `## Simple Explanation`, le 2ᵉ devient `## Key
Concepts`, etc.).

C'est une application directe de l'idée "modèle = génération flexible, code
= contrôle déterministe" : on ne fait plus confiance au modèle pour le
libellé exact des titres, seulement pour le contenu.

### 5. `assemble_final_markdown()`
Applique `force_canonical_headings()` aux trois sorties d'agents (avec la
liste de titres attendue pour chacune), puis concatène le tout sous un titre
principal `# <sujet>`.

### 6. `main()` — le déroulé complet

```python
config = load_configuration()
check_ollama_available(...)
topic = get_topic()

explanation = run_agent(explainer_agent, f"Topic: {topic}")
practice = run_agent(practice_designer_agent, practice_prompt)   # utilise `explanation`
draft = ...  # brouillon = explication + exercice
review = run_agent(reviewer_agent, f"Draft study guide:\n\n{draft}")  # relit le brouillon

final_markdown = assemble_final_markdown(topic, explanation, practice, review)

validation_result = validate_required_sections(final_markdown)
# affiche un avertissement si des sections manquent, sans bloquer

save_markdown_file(OUTPUT_PATH, final_markdown)
```

Chaque étape est protégée :
- Les erreurs de configuration (`EnvironmentError`, `ConnectionError`,
  `ValueError` pour un sujet vide) sont attrapées avant même de lancer un
  agent.
- L'exécution des trois agents est entourée d'un `try/except Exception`
  large : à cette frontière (appel réseau vers Ollama via LiteLLM), de
  nombreux types d'erreurs peuvent survenir (modèle introuvable, connexion
  perdue en cours de route...) qu'il est difficile d'énumérer précisément —
  on affiche donc un message générique mais actionnable.
- L'écriture du fichier final est protégée par un `try/except OSError`
  séparé.

Le programme retourne un code de sortie (`0` succès, `1` échec), ce qui
permet de l'utiliser dans un script ou une CI.

---

## Pourquoi cette architecture ?

- **Un fichier = une responsabilité.** `agent_executor.py` sait exécuter un
  agent ADK, mais ne sait rien du contenu des prompts. Chaque `*_agent.py`
  connaît son rôle mais ignore comment il est exécuté. `main.py` orchestre
  sans connaître les détails d'implémentation d'ADK.
- **Séparer génération (LLM) et vérification (code).** Les outils
  (`file_writer.py`, `validation.py`) ne dépendent d'aucune librairie IA :
  ils sont testables indépendamment et fiables à 100%, contrairement au
  texte généré par le modèle.
- **Compenser les limites d'un petit modèle local par du code, pas par des
  prompts toujours plus longs.** `force_canonical_headings()` est la
  meilleure illustration de ce principe dans ce projet.
