import argparse
import time
from datetime import UTC, datetime

from rich.console import Console

from recon.dir_fuzzer import fuzz_directories
from recon.port_scanner import scan_ports
from recon.results import HostResult, PathResult, PortResult, ScanResult
from recon.subdomain_enum import enumerate_subdomains
from recon.target import Target
from report.report_generator import generate_report

console = Console()


def banner():
    console.print("=" * 60, style="bold red")
    console.print(
        "🔴 Recon Framework - Attack Surface Mapper",
        style="bold red",
    )
    console.print("=" * 60, style="bold red")


def main():
    parser = argparse.ArgumentParser(
        description="Recon Framework",
    )

    parser.add_argument(
        "target",
        help="Target domain, IP address, or URL",
    )

    parser.add_argument(
        "--threads",
        type=int,
        default=40,
        help="Thread count",
    )

    parser.add_argument(
        "--wordlist",
        default="dir_wordlist.txt",
        help="Directory wordlist",
    )

    args = parser.parse_args()

    start_time = time.time()

    banner()

    # ==============================
    # Target Parsing
    # ==============================

    target = Target.parse(args.target)

    console.print(f"\n[cyan][+] Target:[/cyan] {target.host}")

    console.print(f"[cyan][+] Target Type:[/cyan] {target.target_type.value}\n")

    # ==============================
    # Subdomain Enumeration
    # ==============================

    if target.is_domain:
        subdomains, live, dead = enumerate_subdomains(
            target.host,
            "wordlist.txt",
        )

        if not live:
            console.print(
                "\n[yellow][!] No Live Subdomains Found. "
                "Using main target...[/yellow]\n"
            )
            live = [target.host]

    else:
        console.print(
            "\n[yellow][!] Subdomain Enumeration Skipped For IP Target.[/yellow]\n"
        )

        subdomains = []
        dead = 0
        live = [target.host]

    # ==============================
    # Port Scanning
    # ==============================

    console.print("\n[bold magenta]⚔️ Port Scanning Phase[/bold magenta]\n")

    scan_results = ScanResult(
        target=target,
        started_at=datetime.now(UTC),
    )

    for host in live:
        ports = scan_ports(host)

        host_result = HostResult(
            host=host,
            ports=[
                PortResult(
                    port=port["port"],
                    service=port["service"],
                    product=port["product"],
                    version=port["version"],
                )
                for port in ports
            ],
        )

        scan_results.hosts.append(host_result)

    # ==============================
    # Directory Discovery
    # ==============================

    console.print("\n[bold green]🔍 Directory Discovery Phase[/bold green]\n")

    for host_result in scan_results.hosts:
        web_ports = [
            port for port in host_result.ports if port.service in {"http", "https"}
        ]

        for port in web_ports:
            scheme = port.service

            web_target = Target(
                host=host_result.host,
                target_type=target.target_type,
                scheme=scheme,
                port=port.port,
            )

            directories = fuzz_directories(
                web_target,
                args.wordlist,
                args.threads,
            )

            host_result.paths.extend(
                PathResult(
                    url=directory["url"],
                    status=directory["status"],
                )
                for directory in directories
            )

    # ==============================
    # Summary
    # ==============================

    total_ports = sum(len(host.ports) for host in scan_results.hosts)

    total_paths = sum(len(host.paths) for host in scan_results.hosts)

    console.print("\n[bold blue]📊 Recon Summary[/bold blue]\n")

    console.print("[bold]Targets[/bold]")
    console.print(f"  Subdomains Found   {len(subdomains)}")
    console.print(f"  Live Targets       {len(live)}")
    console.print(f"  Dead Subdomains    {dead}")

    console.print("\n[bold]Network[/bold]")
    console.print(f"  Open Ports         {total_ports}")

    console.print("\n[bold]Web[/bold]")
    console.print(f"  Discovered Paths   {total_paths}")

    # ==============================
    # Open Ports & Services
    # ==============================

    console.print("\n[bold]Open Ports & Services:[/bold]")

    for host_result in scan_results.hosts:
        if host_result.ports:
            console.print(f"\n[cyan]{host_result.host}[/cyan]")

            for port in host_result.ports:
                console.print(
                    f"   → Port {port.port} | "
                    f"{port.service} "
                    f"{port.product} "
                    f"{port.version}"
                )

        else:
            console.print(f"\n{host_result.host} → No open ports")

    # ==============================
    # Discovered Paths
    # ==============================

    console.print("\n[bold]Discovered Paths:[/bold]")

    for host_result in scan_results.hosts:
        if host_result.paths:
            console.print(f"\n[cyan]{host_result.host}[/cyan]")

            for path in host_result.paths:
                console.print(f"   → {path.url} ({path.status})")

        else:
            console.print(f"\n{host_result.host} → No paths found")

    # ==============================
    # Report
    # ==============================

    generate_report(scan_results)

    end_time = time.time()

    console.print(f"\n⏱️ Time taken: {end_time - start_time:.2f} seconds")

    console.print("\n[green][✔] Recon Completed[/green]\n")


if __name__ == "__main__":
    main()
