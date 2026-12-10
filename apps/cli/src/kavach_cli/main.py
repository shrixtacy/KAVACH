"""KAVACH CLI (`kavach`) entrypoint."""

from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from kavach_cli.local_mode import run_local_scan
from kavach_core.enums import VerificationMethod
from kavach_policy import OwnershipVerifier
from kavach_remediation import generate_pq_tls_config
from kavach_reporting import render_csv, render_html, render_markdown, render_sarif

app = typer.Typer(
    name="kavach",
    help="KAVACH — Open-Source Quantum-Readiness & Agentic Pentest Platform.\n"
    "Responsible use: only scan targets you own or have written permission to test.",
    no_args_is_help=True,
)
gateway_app = typer.Typer(help="PQ-TLS gateway & config generator commands")
app.add_typer(gateway_app, name="gateway")

console = Console()


@app.command()
def scan(
    target: str = typer.Argument(..., help="Domain, URL, or local repository path"),
    kind: str = typer.Option("auto", help="auto | tls | repo | full"),
    output: str = typer.Option("table", help="table | json | sarif | markdown | html | csv"),
    cbom_out: Path | None = typer.Option(None, help="Write CycloneDX 1.6 CBOM JSON to file"),
    allow_private: bool = typer.Option(False, help="Allow private/loopback IPs (for local labs)"),
) -> None:
    """Run a local Quantum-Readiness & security scan."""
    result, score, cbom = run_local_scan(target, kind=kind, allow_private=allow_private)

    if cbom_out is not None:
        cbom_out.write_text(json.dumps(cbom, indent=2), encoding="utf-8")
        console.print(f"[green]CBOM written to {cbom_out}[/green]")

    if output == "json":
        typer.echo(
            json.dumps(
                {
                    "score": score.score,
                    "grade": score.grade,
                    "findings": [f.model_dump(mode="json") for f in result.findings],
                    "cbom": cbom,
                },
                indent=2,
            )
        )
        return
    if output == "sarif":
        typer.echo(render_sarif(result))
        return
    if output == "markdown":
        typer.echo(render_markdown(result, score))
        return
    if output == "html":
        typer.echo(render_html(result, score))
        return
    if output == "csv":
        typer.echo(render_csv(result))
        return

    console.print(
        Panel.fit(
            f"[bold cyan]Target:[/bold cyan] {target}\n"
            f"[bold green]Quantum Readiness Score:[/bold green] {score.score}/100 (Grade {score.grade})\n"
            f"[bold]Crypto Assets:[/bold] {score.total_assets} "
            f"(Vulnerable: {score.vulnerable_assets}, Safe: {score.safe_assets})\n"
            f"[bold]Findings:[/bold] {len(result.findings)}",
            title="KAVACH Scan Summary",
        )
    )

    if result.findings:
        table = Table(title="Findings")
        table.add_column("Severity", style="bold")
        table.add_column("Title")
        table.add_column("Location")
        table.add_column("Tool")
        for f in result.findings:
            table.add_row(f.severity.value.upper(), f.title, f.location.to_uri(), f.source_tool)
        console.print(table)


@app.command()
def cbom(
    target: str = typer.Argument(..., help="Domain or local repository path"),
    out: Path | None = typer.Option(None, help="Output file path"),
) -> None:
    """Generate a CycloneDX 1.6 CBOM for a domain or repository."""
    _, _, cbom_doc = run_local_scan(target)
    rendered = json.dumps(cbom_doc, indent=2)
    if out:
        out.write_text(rendered, encoding="utf-8")
        console.print(f"[green]Saved CycloneDX 1.6 CBOM to {out}[/green]")
    else:
        typer.echo(rendered)


@app.command()
def verify(
    domain: str = typer.Argument(..., help="Domain to generate ownership challenge for"),
    method: VerificationMethod = typer.Option(VerificationMethod.DNS_TXT),
) -> None:
    """Create an ownership verification token (DNS TXT or .well-known file)."""
    verifier = OwnershipVerifier()
    challenge = verifier.create_challenge(target_id=uuid4(), target_value=domain, method=method)
    console.print(Panel.fit(f"Method: {challenge.method.value}\nRecord:\n{challenge.expected_record}"))


@gateway_app.command("config")
def gateway_config(
    server: str = typer.Option("nginx", help="nginx | caddy | envoy | haproxy | apache"),
    domain: str = typer.Option("example.com", help="Server domain name"),
    upstream: str = typer.Option("http://127.0.0.1:8080", help="Legacy upstream URL"),
) -> None:
    """Generate a hybrid-PQC (X25519MLKEM768) TLS config for your reverse proxy."""
    typer.echo(generate_pq_tls_config(server, domain=domain, upstream=upstream))  # type: ignore[arg-type]


@app.command()
def init(path: Path = typer.Option(Path("kavach-crypto.yaml"))) -> None:
    """Create a starter kavach-crypto.yaml crypto-agility policy file."""
    content = (
        "policy: hybrid-preferred\n"
        "kem:\n"
        "  primary: ml-kem-768\n"
        "  hybrid_with: x25519\n"
        "signature:\n"
        "  primary: ml-dsa-65\n"
        "  hybrid_with: ecdsa-p256\n"
    )
    path.write_text(content, encoding="utf-8")
    console.print(f"[green]Created {path}[/green]")
