import argparse
import time

from rich.console import Console

from recon.dir_fuzzer import fuzz_directories
from recon.port_scanner import scan_ports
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

    scan_results = {}

    for host in live:
        scan_results[host] = scan_ports(host)

    # ==============================
    # Directory Discovery
    # ==============================

    console.print("\n[bold green]🔍 Directory Discovery Phase[/bold green]\n")

    dir_results = {}

    for host in live:
        dir_results[host] = fuzz_directories(
            target,
            args.wordlist,
            args.threads,
        )

    # ==============================
    # Summary
    # ==============================

    total_ports = sum(len(ports) for ports in scan_results.values())

    total_paths = sum(len(paths) for paths in dir_results.values())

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

    for host, ports in scan_results.items():
        if ports:
            console.print(f"\n[cyan]{host}[/cyan]")

            for port in ports:
                console.print(
                    f"   → Port {port['port']} | "
                    f"{port['service']} "
                    f"{port['product']} "
                    f"{port['version']}"
                )

        else:
            console.print(f"\n{host} → No open ports")

    # ==============================
    # Discovered Paths
    # ==============================

    console.print("\n[bold]Discovered Paths:[/bold]")

    for host, directories in dir_results.items():
        if directories:
            console.print(f"\n[cyan]{host}[/cyan]")

            for directory in directories:
                console.print(f"   → {directory['url']} ({directory['status']})")

        else:
            console.print(f"\n{host} → No paths found")

    # ==============================
    # Report
    # ==============================

    generate_report(
        target.host,
        scan_results,
        dir_results,
    )

    end_time = time.time()

    console.print(f"\n⏱️ Time taken: {end_time - start_time:.2f} seconds")

    console.print("\n[green][✔] Recon Completed[/green]\n")


if __name__ == "__main__":
    main()
