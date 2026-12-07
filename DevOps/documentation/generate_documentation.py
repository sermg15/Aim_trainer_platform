
import argparse
import json

from multiprocessing import context
from pathlib import Path


def load_context(file_path):
    """Lee el JSON y devuelve un diccionario."""

    with open(file_path, "r", encoding="utf-8") as file:
        context = json.load(file)

    if context.get("contextVersion") != "1.0":
        raise ValueError("Unsupported context version")

    for field in ("repository", "taskIds", "commits", "changedFiles"):
        if field not in context:
            raise ValueError(f"Missing field: {field}")

    return context


def generate_markdown(context):
    """Convierte el contexto a un documento Markdown."""

    repository = context["repository"]
    pull_request = context.get("pullRequest") or {}
    ci = context.get("ci") or {}

    lines = [
        "# Registro automático de cambios",
        "",
        "> Documento generado automáticamente desde Git.",
        "",
        "## Información general",
        "",
        f"- Repositorio: {repository['name']}",
        f"- Generado: {context.get('generatedAt', 'No disponible')[:10]}",
        f"- Rama origen: {repository.get('sourceBranch') or 'No disponible'}",
        f"- Rama destino: {repository.get('targetBranch') or 'No disponible'}",
        f"- Commit analizado: {repository['headCommit']}",
        ""
    ]

    if pull_request:
        lines.extend([
            "## Pull Request",
            "",
            f"- Número: {pull_request.get('number', 'No disponible')}",
            f"- Título: {pull_request.get('title') or 'No disponible'}",
            f"- URL: {pull_request.get('url') or 'No disponible'}",
            ""
        ])

    lines.extend(["## Tareas relacionadas", ""])

    for task_id in context["taskIds"]:
        lines.append(f"- {task_id}")

    if not context["taskIds"]:
        lines.append("No se identificaron tareas.")

    lines.extend(["", "## Commits", ""])

    for commit in context["commits"]:
        lines.append(f"### {commit['sha'][:7]}")
        lines.append("")

        message = commit["message"].splitlines()
        for line in message:
            lines.append(f"> {line}")
        lines.append("")

    if not context["commits"]:
        lines.append("No se encontraron commits.")

    lines.extend(["", "## Archivos modificados", ""])

    lines.append("| Archivo | Estado |")
    lines.append("| --- | --- |")

    for file in context["changedFiles"]:
        path = file["path"].replace("|", "\\|").replace("`", "\\`")
        status = file["status"]
        lines.append(f"| `{path}` | {status} |")

    if not context["changedFiles"]:
        lines.append("| Sin cambios | - |")

    lines.extend(["", "## Validación CI", ""])

    if ci:
        lines.append(f"- Sistema: {ci.get('provider', 'No disponible')}")
        lines.append(f"- Resultado: {ci.get('result') or 'No disponible'}")
        lines.append(f"- Build: {ci.get('buildNumber') or 'No disponible'}")
    else:
        lines.append("No se dispone de información de CI.")

    lines.append("")

    return "\n".join(lines)


def save_markdown(file_path, content):
    """Guarda el Markdown generado."""

    output = Path(file_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    output.write_text(content, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(
        description="Generate Markdown documentation from JSON."
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Path to context.json"
    )

    parser.add_argument(
        "--output",
        default="documentation/output/documentation.md",
        help="Path to generated Markdown file"
    )

    args = parser.parse_args()

    context = load_context(args.input)
    markdown = generate_markdown(context)
    save_markdown(args.output, markdown)

    print(f"Documentation generated: {args.output}")


if __name__ == "__main__":
    main()
