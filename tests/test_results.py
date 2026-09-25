from datetime import UTC, datetime

from recon.results import (
    HostResult,
    PathResult,
    PortResult,
    ScanResult,
)
from recon.target import Target


def test_port_result():
    result = PortResult(
        port=8000,
        service="http",
        product="SimpleHTTPServer",
        version="0.6",
    )

    assert result.port == 8000
    assert result.service == "http"
    assert result.product == "SimpleHTTPServer"
    assert result.version == "0.6"


def test_path_result():
    result = PathResult(
        url="http://127.0.0.1:8000/admin",
        status=200,
    )

    assert result.url.endswith("/admin")
    assert result.status == 200


def test_host_result():
    result = HostResult(host="127.0.0.1")

    result.ports.append(
        PortResult(
            port=8000,
            service="http",
            product="SimpleHTTPServer",
            version="0.6",
        )
    )

    result.paths.append(
        PathResult(
            url="http://127.0.0.1:8000/admin",
            status=200,
        )
    )

    assert result.host == "127.0.0.1"
    assert len(result.ports) == 1
    assert len(result.paths) == 1


def test_scan_result():
    target = Target.parse("127.0.0.1")

    result = ScanResult(
        target=target,
        started_at=datetime.now(UTC),
        duration=6.25,
        live_targets=["127.0.0.1"],
    )

    assert result.target.host == "127.0.0.1"
    assert result.duration == 6.25
    assert result.live_targets == ["127.0.0.1"]
    assert result.dead_subdomains == 0
    assert result.hosts == []


def test_scan_result_collections_are_independent():
    target = Target.parse("127.0.0.1")
    started_at = datetime.now(UTC)

    first = ScanResult(
        target=target,
        started_at=started_at,
    )

    second = ScanResult(
        target=target,
        started_at=started_at,
    )

    first.live_targets.append("127.0.0.1")

    assert first.live_targets == ["127.0.0.1"]
    assert second.live_targets == []
