import json
import os
from dataclasses import asdict
from datetime import UTC, datetime

from recon.results import ScanResult


def generate_report(scan_result: ScanResult):

    report = {
        "target": scan_result.target.host,
        "timestamp": datetime.now(UTC).isoformat(),
        "ports": {},
        "directories": {},
    }

    for host in scan_result.hosts:
        report["ports"][host.host] = [asdict(port) for port in host.ports]

        report["directories"][host.host] = [asdict(path) for path in host.paths]

    os.makedirs("reports", exist_ok=True)

    target = scan_result.target.host
    filename = f"reports/{target.replace(':', '_')}.json"

    with open(filename, "w") as f:
        json.dump(report, f, indent=4)

    print(f"\n[📁] Report saved → {filename}")
