"""Point d'entrée du projet : orchestration séquentielle des agents.

Workflow :
    Sujet -> Explainer Agent -> Practice Designer Agent -> Brouillon
          -> Reviewer Agent -> Assemblage final -> Validation -> Sauvegarde
"""

import sys
import urllib.error
import urllib.request

from dotenv import load_dotenv
import os

from agents.agent_executor import run_agent
from agents.explainer_agent import explainer_agent
from agents.practice_designer_agent import practice_designer_agent
from agents.reviewer_agent import reviewer_agent
from tools.file_writer import save_markdown_file
from tools.validation import validate_required_sections

OUTPUT_PATH = "output/study_guide.md"


def load_configuration() -> dict:
    """Charge et valide les variables d'environnement requises."""
    load_dotenv()

    ollama_api_base = os.environ.get("OLLAMA_API_BASE")
    model_name = os.environ.get("MODEL_NAME")

    missing = [
        name
        for name, value in [
            ("OLLAMA_API_BASE", ollama_api_base),
            ("MODEL_NAME", model_name),
        ]
        if not value
    ]
    if missing:
        raise EnvironmentError(
            "Variable(s) d'environnement manquante(s) : "
            f"{', '.join(missing)}. "
            "Copiez .env.example vers .env et complétez les valeurs."
        )

    return {"ollama_api_base": ollama_api_base, "model_name": model_name}


def check_ollama_available(ollama_api_base: str) -> None:
    """Vérifie qu'Ollama répond à l'adresse configurée."""
    try:
        urllib.request.urlopen(f"{ollama_api_base}/api/version", timeout=3)
    except (urllib.error.URLError, ConnectionError) as error:
        raise ConnectionError(
            f"Impossible de joindre Ollama à l'adresse '{ollama_api_base}'. "
            "Vérifiez qu'Ollama est démarré (`ollama serve`) et que "
            "OLLAMA_API_BASE est correct dans votre .env."
        ) from error


def get_topic() -> str:
    """Récupère le sujet depuis les arguments CLI ou une saisie interactive."""
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:]).strip()
    else:
        topic = input("Entrez un sujet de programmation : ").strip()

    if not topic:
        raise ValueError("Le sujet ne peut pas être vide.")

    return topic


def force_canonical_headings(text: str, canonical_headings: list) -> str:
    """Remplace les titres Markdown détectés par les titres canoniques attendus.

    Le modèle local traduit parfois les titres en français malgré les
    instructions. On garde le contenu généré mais on impose l'ordre et le
    libellé exact des titres attendus, en s'appuyant sur leur position.
    """
    lines = text.strip().splitlines()
    heading_index = 0

    for i, line in enumerate(lines):
        if line.strip().startswith("#") and heading_index < len(canonical_headings):
            lines[i] = canonical_headings[heading_index]
            heading_index += 1

    return "\n".join(lines)


def assemble_final_markdown(topic: str, explanation: str, practice: str, review: str) -> str:
    """Construit le document Markdown final à partir des sorties des agents."""
    explanation = force_canonical_headings(
        explanation,
        ["## Simple Explanation", "## Key Concepts", "## Example", "## Common Mistakes"],
    )
    practice = force_canonical_headings(practice, ["## Practice Exercise"])
    review = force_canonical_headings(
        review, ["## Review Comments", "## Final Summary"]
    )

    return (
        f"# {topic}\n\n"
        f"{explanation.strip()}\n\n"
        f"{practice.strip()}\n\n"
        f"{review.strip()}\n"
    )


def main() -> int:
    try:
        config = load_configuration()
        check_ollama_available(config["ollama_api_base"])
        topic = get_topic()
    except (EnvironmentError, ConnectionError, ValueError) as error:
        print(f"Erreur de configuration : {error}")
        return 1

    try:
        print(f"\n[1/5] Génération de l'explication pour « {topic} »...")
        explanation = run_agent(explainer_agent, f"Topic: {topic}")

        print("[2/5] Conception de l'exercice pratique...")
        practice_prompt = (
            f"Topic: {topic}\n\nExplanation already produced:\n{explanation}"
        )
        practice = run_agent(practice_designer_agent, practice_prompt)

        print("[3/5] Assemblage du brouillon...")
        draft = (
            f"# {topic}\n\n{explanation.strip()}\n\n{practice.strip()}\n"
        )

        print("[4/5] Relecture du brouillon...")
        review = run_agent(reviewer_agent, f"Draft study guide:\n\n{draft}")
    except Exception as error:
        print(
            f"Erreur lors de l'exécution des agents : {error}\n"
            "Vérifiez que le modèle configuré dans MODEL_NAME a bien été "
            "téléchargé avec `ollama pull <modèle>` et qu'Ollama tourne "
            "toujours (`ollama list` pour voir les modèles disponibles)."
        )
        return 1

    final_markdown = assemble_final_markdown(topic, explanation, practice, review)

    print("[5/5] Validation de la structure...")
    validation_result = validate_required_sections(final_markdown)
    if not validation_result["is_valid"]:
        print(
            "Attention : sections manquantes dans le guide final : "
            f"{', '.join(validation_result['missing_sections'])}"
        )
    else:
        print("Validation réussie : toutes les sections requises sont présentes.")

    try:
        result_message = save_markdown_file(OUTPUT_PATH, final_markdown)
    except OSError as error:
        print(f"Erreur lors de la sauvegarde du fichier : {error}")
        return 1

    print(f"\n{result_message}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
