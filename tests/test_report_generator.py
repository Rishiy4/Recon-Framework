import json
from datetime import UTC, datetime

from recon.results import HostResult, PathResult, PortResult, ScanResult
from recon.target import Target
from report.report_generator import generate_report


def test_generate_report(tmp_path, monkeypatch):
    target = Target.parse("127.0.0.1")

    result = ScanResult(
        target=target,
        started_at=datetime.now(UTC),
        live_targets=["127.0.0.1"],
        hosts=[
            HostResult(
                host="127.0.0.1",
                ports=[
                    PortResult(
                        port=8000,
                        service="http",
                        product="SimpleHTTPServer",
                        version="0.6",
                    )
                ],
                paths=[
                    PathResult(
                        url="http://127.0.0.1:8000/admin",
                        status=200,
                    )
                ],
            )
        ],
    )

    monkeypatch.chdir(tmp_path)

    generate_report(result)

    report_file = tmp_path / "reports" / "127.0.0.1.json"

    assert report_file.exists()

    with report_file.open() as file:
        report = json.load(file)

    assert report["target"] == "127.0.0.1"

    assert report["ports"]["127.0.0.1"][0]["port"] == 8000
    assert report["ports"]["127.0.0.1"][0]["service"] == "http"

    assert report["directories"]["127.0.0.1"][0]["url"] == "http://127.0.0.1:8000/admin"

    assert report["directories"]["127.0.0.1"][0]["status"] == 200
