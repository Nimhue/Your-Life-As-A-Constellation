from __future__ import annotations

from pathlib import Path
import typer
from rich.console import Console
from rich.panel import Panel

from .io import load_notes
from .build import build_graph, export_pyvis

app = typer.Typer(add_completion=False)
console = Console()

@app.command()
def build(
    notes_dir: Path = typer.Option(Path("notes"), help="Folder containing .md/.txt notes."),
    out_dir: Path = typer.Option(Path("outputs"), help="Output folder."),
    mode: str = typer.Option("thread", help="thread | islands | whisper | gravity"),
    min_similarity: float = typer.Option(0.22, help="Similarity threshold for edges."),
    max_edges_per_node: int = typer.Option(6, help="Max edges per node."),
):
    """
    Build an interactive constellation from notes.
    """
    notes = load_notes(notes_dir)
    console.print(Panel(f"Loaded [b]{len(notes)}[/b] notes from [b]{notes_dir}[/b]", title="Constellation"))

    G, nodes_df, edges_df = build_graph(
        notes,
        mode=mode,
        min_similarity=min_similarity,
        max_edges_per_node=max_edges_per_node,
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    nodes_csv = out_dir / "notes.csv"
    edges_csv = out_dir / "edges.csv"
    html = out_dir / "constellation.html"

    nodes_df.to_csv(nodes_csv, index=False)
    edges_df.to_csv(edges_csv, index=False)
    export_pyvis(G, html)

    console.print(f"Saved: {nodes_csv}")
    console.print(f"Saved: {edges_csv}")
    console.print(f"Open this in your browser: {html}")

if __name__ == "__main__":
    app()