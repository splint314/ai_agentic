# AI Agents in Python

## Description

Ce projet est un système multi-agents qui génère automatiquement un guide
d'étude Markdown à partir d'un sujet de programmation. Il orchestre trois
agents spécialisés (explication, conception d'exercice, révision) construits
avec **Google ADK**, connectés à un modèle **exécuté localement via Ollama**
grâce au connecteur **LiteLLM**. Aucune donnée n'est envoyée à une API
externe : tout tourne sur la machine locale.

```
Google ADK  →  LiteLLM  →  Ollama  →  Modèle local
```

## Requirements

- Python 3.10+
- [Ollama](https://ollama.com/) installé et lancé localement
- Environ 2 Go d'espace disque libre pour le modèle local
- Aucune clé API n'est nécessaire (tout est local)

## Setup

1. Cloner ou se placer dans le dossier du projet.
2. Créer et activer un environnement virtuel :

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Installer les dépendances Python :

   ```bash
   pip install -r requirements.txt
   ```

4. Installer Ollama (voir la [documentation officielle](https://ollama.com/download)),
   puis vérifier qu'il tourne :

   ```bash
   ollama --version
   ```

5. Télécharger un petit modèle local :

   ```bash
   ollama pull llama3.2:3b
   ```

6. Tester le modèle directement avec Ollama, en dehors de tout code Python,
   avant de connecter quoi que ce soit à ADK :

   ```bash
   ollama run llama3.2:3b "Quelle est la capitale de la France ?"
   ```

   Si le modèle ne répond pas ici, le problème vient d'Ollama et non du code
   Python : inutile de continuer avant d'avoir résolu ce point.

## Configuration

Copier le fichier d'exemple et l'adapter si besoin :

```bash
cp .env.example .env
```

Variables attendues dans `.env` :

| Variable          | Description                                             | Exemple                          |
|-------------------|----------------------------------------------------------|-----------------------------------|
| `OLLAMA_API_BASE` | Adresse locale du serveur Ollama                         | `http://localhost:11434`         |
| `MODEL_NAME`      | Nom du modèle, préfixé par `ollama_chat/` (requis par ADK)| `ollama_chat/llama3.2:3b`        |

Le fichier `.env` n'est jamais commité (voir `.gitignore`). Seul
`.env.example` documente les noms de variables, sans valeur sensible (aucune
clé n'est de toute façon nécessaire ici).

## How to Run

Avec un sujet passé en argument :

```bash
python3 main.py "Python decorators"
```

Ou en mode interactif (le programme demande le sujet) :

```bash
python3 main.py
```

Le guide généré est sauvegardé dans `output/study_guide.md`.

## Example Input

```bash
python3 main.py "Python list comprehensions"
```

## Example Output

```markdown
# Python list comprehensions

## Simple Explanation
Les listes de comprehension sont une façon concise et efficace d'itérer
sur des données en Python...

## Key Concepts
* Syntaxe : `[expression for variable in iterable if condition]`
* ...

## Example
```python
divisibles = [i for i in range(1, 11) if i % 2 == 0]
```

## Common Mistakes
* ...

## Practice Exercise
* ...

## Review Comments
* ...

## Final Summary
* ...
```

(Le fichier complet généré est disponible dans `output/study_guide.md` après
exécution.)

## Project Structure

```
orchestration_ia/
├── agents/
│   ├── __init__.py
│   ├── agent_executor.py        # Utilitaire d'exécution ADK partagé
│   ├── explainer_agent.py       # Agent d'explication
│   ├── practice_designer_agent.py  # Agent de conception d'exercice
│   └── reviewer_agent.py        # Agent de relecture
├── tools/
│   ├── __init__.py
│   ├── file_writer.py           # Sauvegarde du Markdown
│   └── validation.py            # Validation de structure
├── data/                        # Données locales éventuelles (vide pour l'instant)
├── output/                      # Guides Markdown générés
├── main.py                      # Point d'entrée et orchestration séquentielle
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Agents

- **Explainer Agent** (`agents/explainer_agent.py`) : reçoit un sujet et
  produit une explication simple, les concepts clés, un exemple et les
  erreurs fréquentes.
- **Practice Designer Agent** (`agents/practice_designer_agent.py`) : reçoit
  le sujet et l'explication déjà générée, et conçoit un exercice pratique
  court sans réécrire l'explication.
- **Reviewer Agent** (`agents/reviewer_agent.py`) : reçoit le brouillon
  complet du guide et produit des commentaires de relecture ainsi qu'un
  résumé final, sans régénérer le contenu existant.

Chaque agent a une responsabilité unique et ne recouvre pas le rôle des
autres, afin de garder le pipeline lisible et prévisible.

## Tools

- **`save_markdown_file`** (`tools/file_writer.py`) : écrit un contenu
  Markdown sur disque (crée le dossier parent si nécessaire) et retourne un
  message de confirmation avec le chemin du fichier.
- **`validate_required_sections`** (`tools/validation.py`) : vérifie de
  façon déterministe que le Markdown final contient les huit sections
  attendues (Topic, Simple Explanation, Key Concepts, Example, Practice
  Exercise, Common Mistakes, Review Comments, Final Summary) et retourne les
  sections manquantes le cas échéant.

## Self-Validation Checklist

- [x] La structure du dépôt sépare agents, outils, données et sorties.
- [x] Le modèle local répond via `ollama run` avant toute intégration ADK.
- [x] L'Explainer Agent produit une explication structurée pour au moins
      deux sujets différents.
- [x] `save_markdown_file` écrit correctement un fichier dans `output/`.
- [x] `validate_required_sections` détecte les sections manquantes.
- [x] Le Practice Designer Agent s'appuie sur l'explication sans la
      réécrire.
- [x] Le Reviewer Agent commente le brouillon sans le régénérer entièrement.
- [x] Le pipeline séquentiel complet s'exécute de bout en bout et sauvegarde
      un fichier validé.
- [x] Les erreurs de configuration courantes (variables manquantes, Ollama
      indisponible, sujet vide, échec d'écriture) affichent un message
      clair.

## Reflection

**Quelle est la différence entre un appel direct à un LLM et un agent IA ?**
Un appel direct à un LLM est une interaction unique : on envoie un prompt,
on reçoit du texte, et toute la logique de contrôle (que faire du résultat,
comment enchaîner les étapes) reste à la charge du code appelant. Un agent,
tel que défini ici avec ADK, encapsule un rôle, des instructions et
potentiellement des outils, et peut être orchestré dans un pipeline où
chaque agent a une responsabilité limitée et bien définie. Le système
devient composable : on peut remplacer, tester ou améliorer un agent sans
toucher aux autres, ce qui serait beaucoup plus difficile avec un unique
gros prompt monolithique envoyé directement au modèle.

**Quel est le rôle de chaque agent dans ce système ?**
L'Explainer Agent gère la pédagogie initiale (expliquer un sujet). Le
Practice Designer Agent transforme cette explication en un exercice
actionnable. Le Reviewer Agent joue un rôle de contrôle qualité en relisant
le brouillon assemblé et en signalant ses faiblesses. Chacun a une entrée et
une sortie clairement délimitées, ce qui évite les redondances observées
quand un seul agent essaie de tout faire à la fois.

**Quel est le rôle de chaque outil dans ce système ?**
`save_markdown_file` rend la persistance déterministe : peu importe ce que
le modèle génère, l'écriture sur disque se comporte toujours de la même
façon. `validate_required_sections` fait de même pour le contrôle de
structure : plutôt que de faire confiance au modèle pour respecter un format
donné, on vérifie mécaniquement la présence des sections attendues après
génération, et on assemble même les titres finaux de façon déterministe
(voir `force_canonical_headings` dans `main.py`) plutôt que d'espérer que le
modèle les reproduise à l'identique.

**Quelle a été la partie la plus difficile du projet ?**
La fiabilité du formatage produit par le petit modèle local. Avec des
instructions rédigées en français, le modèle avait tendance à traduire les
titres Markdown attendus (par exemple "Practice Exercise" devenait
"Exercice Pratique"), ou à dupliquer entièrement sa réponse. La solution
retenue a été double : simplifier au maximum les prompts (moins de règles
explicites, un gabarit concret à remplir) et rendre l'assemblage final
déterministe côté code, en remplaçant les titres détectés par les titres
canoniques attendus plutôt que de dépendre entièrement du respect du prompt
par le modèle.

**Quelle limitation avez-vous observée avec le modèle choisi ?**
`llama3.2:3b` (exécuté en local sur CPU) suit correctement des instructions
courtes et simples, mais devient inconsistant dès que le prompt contient
trop de règles ou de mise en forme complexe : titres traduits, contenu
dupliqué, ou sections répétées sous forme de variantes. Un modèle plus petit
(`llama3.2:1b`) testé initialement était encore moins fiable sur ce plan,
avec des répétitions massives et des sections manquantes. Le compromis
taille/qualité/vitesse reste le principal défi d'un déploiement 100% local
sur du matériel grand public.

## Known Limitations

- Le système dépend d'un modèle local relativement petit ; la qualité et la
  cohérence du texte généré sont inférieures à celles d'un grand modèle
  hébergé.
- Le respect strict du format Markdown par le modèle n'est pas garanti ; le
  projet compense cela par un assemblage déterministe des titres, mais le
  contenu lui-même (texte des sections) n'est pas revalidé sémantiquement.
- Aucune gestion de historique/mémoire multi-session n'est implémentée : le
  pipeline traite un seul sujet par exécution.
- Les temps de génération dépendent fortement du matériel local (CPU/GPU
  disponible) et peuvent être lents sur des machines modestes.

## Troubleshooting

- **`Erreur de configuration : Variable(s) d'environnement manquante(s)`** :
  vérifiez que le fichier `.env` existe (copiez `.env.example`) et contient
  bien `OLLAMA_API_BASE` et `MODEL_NAME`.
- **`Impossible de joindre Ollama`** : démarrez Ollama (`ollama serve`, ou
  vérifiez qu'il tourne déjà avec `ollama list`) et vérifiez l'adresse dans
  `.env`.
- **Erreur lors de l'exécution des agents / modèle introuvable** : assurez-vous
  d'avoir bien exécuté `ollama pull <modèle>` pour le modèle indiqué dans
  `MODEL_NAME`, et que le nom correspond exactement (`ollama list`).
- **Sections manquantes après validation** : le modèle local peut produire un
  formatage imparfait ; relancez la génération, ou envisagez un modèle plus
  grand si le problème persiste.
- **Le sujet est vide** : le programme refuse un sujet vide ou composé
  uniquement d'espaces ; indiquez un sujet valide en argument ou lors de la
  saisie interactive.
