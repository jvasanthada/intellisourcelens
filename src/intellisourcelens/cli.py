from pathlib import Path

import typer
from rich import print
from rich.table import Table

from intellisourcelens.datasets.loaders import load_table
from intellisourcelens.analytics.features import build_supplier_features
from intellisourcelens.analytics.scoring import score_suppliers
from intellisourcelens.analytics.optimization import spend_optimization_opportunities
from intellisourcelens.governance.responsible_ai import (
    data_quality_report,
    representation_proxy_check,
)
from intellisourcelens.insights.cards import InsightCard, render_cards
from intellisourcelens.insights.prompts import build_genai_prompt

app = typer.Typer(help="intellisourcelens: AI-powered sourcing analytics CLI")


@app.command()
def analyze(input_file: Path) -> None:
    """
    Analyze a supplier dataset and produce scores, optimization signals,
    governance findings, and a GenAI-ready prompt.
    """
    df = load_table(input_file)

    features = build_supplier_features(df)
    ranked = score_suppliers(features)
    optimization = spend_optimization_opportunities(df)
    findings = data_quality_report(df) + representation_proxy_check(df)

    cards = [
        InsightCard(
            title="Supplier intelligence ranking",
            summary="Suppliers ranked using delivery, quality, ESG, and spend concentration signals.",
            data={"top_suppliers": ranked.head(5).to_dict(orient="records")},
        )
    ]

    if not optimization.empty:
        cards.append(
            InsightCard(
                title="Spend optimization signals",
                summary="Category-level sourcing opportunities identified from supplier spread and spend concentration.",
                data={"top_categories": optimization.head(5).to_dict(orient="records")},
            )
        )

    if findings:
        cards.append(
            InsightCard(
                title="Responsible AI findings",
                summary="Lightweight governance checks detected data quality or representation risks.",
                data={"findings": [f.__dict__ for f in findings]},
            )
        )

    print("[bold green]Insight Summary[/bold green]")
    print(render_cards(cards))

    top_table = Table(title="Top Suppliers")
    for col in ["supplier_id", "intelligence_score", "late_risk", "quality_risk", "esg_risk", "spend_share"]:
        top_table.add_column(col)

    for _, row in ranked.head(10).iterrows():
        top_table.add_row(*[str(row[c]) for c in top_table.columns.keys()])

    print(top_table)

    if findings:
        print("\n[bold yellow]Governance Findings[/bold yellow]")
        for item in findings:
            print(f"- [{item.severity}] {item.message}")

    prompt_payload = {
        "top_suppliers": ranked.head(5).to_dict(orient="records"),
        "optimization": optimization.head(5).to_dict(orient="records"),
        "findings": [f.__dict__ for f in findings],
    }

    print("\n[bold cyan]GenAI Prompt[/bold cyan]")
    print(build_genai_prompt(prompt_payload))


if __name__ == "__main__":
    app()
