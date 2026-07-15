"""Outil déterministe pour valider la structure d'un guide d'étude Markdown."""

REQUIRED_SECTIONS = [
    "Topic",
    "Simple Explanation",
    "Key Concepts",
    "Example",
    "Practice Exercise",
    "Common Mistakes",
    "Review Comments",
    "Final Summary",
]


def validate_required_sections(markdown: str) -> dict:
    """Vérifie que toutes les sections requises sont présentes dans le Markdown.

    La recherche se fait sur les titres de niveau 1 ou 2 (# ou ##) qui
    correspondent au nom de la section, insensible à la casse.

    Args:
        markdown: Contenu Markdown à valider.

    Returns:
        Un dictionnaire avec "is_valid" (bool) et "missing_sections" (list[str]).
    """
    missing = []
    lines = [line.strip().lower() for line in markdown.splitlines()]

    has_h1 = any(line.startswith("# ") and not line.startswith("## ") for line in lines)
    if not has_h1:
        missing.append("Topic")

    for section in REQUIRED_SECTIONS:
        if section == "Topic":
            continue
        heading = f"## {section.lower()}"
        if not any(line.startswith(heading) for line in lines):
            missing.append(section)

    return {
        "is_valid": len(missing) == 0,
        "missing_sections": missing,
    }
