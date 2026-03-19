import json
import os
import datetime


def generate_report(target, scan_results, dir_results):

    report = {
        "target": target,
        "timestamp": str(datetime.datetime.now()),
        "ports": scan_results,
        "directories": dir_results
    }

    os.makedirs("reports", exist_ok=True)

    filename = f"reports/{target.replace(':', '_')}.json"

    with open(filename, "w") as f:
        json.dump(report, f, indent=4)

    print(f"\n[📁] Report saved → {filename}")
