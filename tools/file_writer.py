"""Outil déterministe pour sauvegarder du contenu Markdown sur disque."""

from pathlib import Path


def save_markdown_file(file_path: str, content: str) -> str:
    """Écrit le contenu Markdown fourni dans le fichier indiqué.

    Args:
        file_path: Chemin du fichier de destination (ex: "output/study_guide.md").
        content: Contenu Markdown à écrire.

    Returns:
        Un message de succès contenant le chemin absolu du fichier écrit.

    Raises:
        OSError: Si l'écriture du fichier échoue (permissions, disque plein, etc.).
    """
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    try:
        path.write_text(content, encoding="utf-8")
    except OSError as error:
        raise OSError(f"Impossible d'écrire le fichier '{path}': {error}") from error

    return f"Fichier sauvegardé avec succès : {path.resolve()}"
