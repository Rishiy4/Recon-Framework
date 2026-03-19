import sys
import time
import argparse
from rich import print
from rich.console import Console

from recon.subdomain_enum import enumerate_subdomains
from recon.port_scanner import scan_ports
from recon.dir_fuzzer import fuzz_directories
from report.report_generator import generate_report

console = Console()


def banner():
    console.print("=" * 60, style="bold red")
    console.print("🔴 Recon Framework - Attack Surface Mapper", style="bold red")
    console.print("=" * 60, style="bold red")


def main():

    parser = argparse.ArgumentParser(description="Recon Framework")

    parser.add_argument("target", help="Target domain or host")
    parser.add_argument("--threads", type=int, default=40, help="Thread count")
    parser.add_argument("--wordlist", default="dir_wordlist.txt", help="Directory wordlist")

    args = parser.parse_args()

    start_time = time.time()

    banner()

    target = args.target

    console.print(f"\n[cyan][+] Target:[/cyan] {target}\n")

    # ==============================
    # Subdomain Enumeration
    # ==============================

    subdomains, live, dead = enumerate_subdomains(target, "wordlist.txt")

    if not live:
        console.print("\n[yellow][!] No live subdomains found. Using main target...[/yellow]\n")
        live = [target]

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
        dir_results[host] = fuzz_directories(host, args.wordlist, args.threads)

    # ==============================
    # Summary
    # ==============================

    console.print("\n[bold blue]📊 Recon Summary[/bold blue]\n")

    console.print(f"[+] Total Found: {len(subdomains)}")
    console.print(f"[🔥] Live Targets: {len(live)}")
    console.print(f"[-] Dead Subdomains: {dead}")

    console.print("\n[bold]Open Ports & Services:[/bold]")

    for host, ports in scan_results.items():
        if ports:
            console.print(f"\n[cyan]{host}[/cyan]")
            for p in ports:
                console.print(
                    f"   → Port {p['port']} | {p['service']} {p['product']} {p['version']}"
                )
        else:
            console.print(f"\n{host} → No open ports")

    console.print("\n[bold]Discovered Paths:[/bold]")

    for host, dirs in dir_results.items():
        if dirs:
            console.print(f"\n[cyan]{host}[/cyan]")
            for d in dirs:
                console.print(f"   → {d['url']} ({d['status']})")
        else:
            console.print(f"\n{host} → No paths found")

    # ==============================
    # Report
    # ==============================

    generate_report(target, scan_results, dir_results)

    end_time = time.time()

    console.print(f"\n⏱️ Time taken: {end_time - start_time:.2f} seconds")
    console.print("\n[green][✔] Recon Completed[/green]\n")


if __name__ == "__main__":
    main()
