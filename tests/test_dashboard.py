"""
tests/test_dashboard.py

Tests for the dashboard loader and Flask routes.

Covers:
- report discovery
- valid report loading and normalisation
- invalid/missing/malformed report handling
- path traversal rejection
- Flask route availability
- overview / ports / web / subdomains / reports routes
- multiple report support
"""

from __future__ import annotations

import json
from unittest.mock import patch

import pytest

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def reports_dir(tmp_path):
    """Create a temporary reports/ directory with sample reports."""
    rdir = tmp_path / "reports"
    rdir.mkdir()

    # Valid IP target report
    ip_report = {
        "target": "127.0.0.1",
        "timestamp": "2026-09-25T14:02:16.876542+00:00",
        "ports": {
            "127.0.0.1": [
                {"port": 8000, "service": "http", "product": "SimpleHTTPServer", "version": "0.6"}
            ]
        },
        "directories": {
            "127.0.0.1": [
                {"url": "http://127.0.0.1:8000/admin", "status": 200},
                {"url": "http://127.0.0.1:8000/.git", "status": 200},
            ]
        },
    }
    (rdir / "127.0.0.1.json").write_text(json.dumps(ip_report), encoding="utf-8")

    # Valid domain target report
    domain_report = {
        "target": "example.com",
        "timestamp": "2026-09-25T10:00:00+00:00",
        "ports": {
            "example.com": [
                {"port": 443, "service": "https", "product": "", "version": ""}
            ]
        },
        "directories": {
            "example.com": [
                {"url": "https://example.com/login", "status": 200},
            ]
        },
    }
    (rdir / "example.com.json").write_text(json.dumps(domain_report), encoding="utf-8")

    # Malformed JSON
    (rdir / "broken.json").write_text("{not valid json", encoding="utf-8")

    return rdir


@pytest.fixture()
def empty_reports_dir(tmp_path):
    """Create an empty reports/ directory."""
    rdir = tmp_path / "reports"
    rdir.mkdir()
    return rdir


@pytest.fixture()
def loader(reports_dir):
    """Return the loader module pointed at the temp reports directory."""
    import dashboard.loader as ldr

    with patch.object(ldr, "REPORTS_DIR", reports_dir):
        yield ldr


@pytest.fixture()
def flask_client(reports_dir):
    """Flask test client with loader pointing at temp reports directory."""
    import dashboard.loader as ldr
    from dashboard.app import app

    app.config["TESTING"] = True

    with patch.object(ldr, "REPORTS_DIR", reports_dir), app.test_client() as client:
        yield client


# ---------------------------------------------------------------------------
# loader.py — list_reports
# ---------------------------------------------------------------------------


class TestListReports:
    def test_returns_entries_for_each_json(self, loader):
        entries = loader.list_reports()
        filenames = {e["filename"] for e in entries}
        assert "127.0.0.1.json" in filenames
        assert "example.com.json" in filenames

    def test_each_entry_has_expected_keys(self, loader):
        entries = loader.list_reports()
        for e in entries:
            assert "filename" in e
            assert "target" in e
            assert "timestamp" in e

    def test_unreadable_entry_marked(self, loader):
        entries = loader.list_reports()
        broken = next((e for e in entries if e["filename"] == "broken.json"), None)
        assert broken is not None
        assert broken["target"] == "(unreadable)"

    def test_empty_dir_returns_empty_list(self, empty_reports_dir):
        import dashboard.loader as ldr

        with patch.object(ldr, "REPORTS_DIR", empty_reports_dir):
            assert ldr.list_reports() == []

    def test_missing_dir_returns_empty_list(self, tmp_path):
        import dashboard.loader as ldr

        with patch.object(ldr, "REPORTS_DIR", tmp_path / "nonexistent"):
            assert ldr.list_reports() == []


# ---------------------------------------------------------------------------
# loader.py — load_report
# ---------------------------------------------------------------------------


class TestLoadReport:
    def test_valid_ip_report(self, loader):
        report = loader.load_report("127.0.0.1.json")
        assert report["target"] == "127.0.0.1"
        assert report["target_type"] == "ip"
        assert len(report["hosts"]) == 1
        host = report["hosts"][0]
        assert host["host"] == "127.0.0.1"
        assert len(host["ports"]) == 1
        assert len(host["paths"]) == 2

    def test_valid_domain_report(self, loader):
        report = loader.load_report("example.com.json")
        assert report["target"] == "example.com"
        assert report["target_type"] == "domain"

    def test_port_normalisation(self, loader):
        report = loader.load_report("127.0.0.1.json")
        port = report["hosts"][0]["ports"][0]
        assert port["port"] == 8000
        assert port["service"] == "http"
        assert port["product"] == "SimpleHTTPServer"
        assert port["version"] == "0.6"

    def test_empty_product_becomes_dash(self, loader):
        report = loader.load_report("example.com.json")
        port = report["hosts"][0]["ports"][0]
        assert port["product"] == "—"
        assert port["version"] == "—"

    def test_path_normalisation(self, loader):
        report = loader.load_report("127.0.0.1.json")
        path = report["hosts"][0]["paths"][0]
        assert "url" in path
        assert "status" in path
        assert "status_class" in path
        assert path["status_class"] == "status-2xx"

    def test_malformed_json_raises_report_error(self, loader):
        with pytest.raises(loader.ReportError, match="Malformed JSON"):
            loader.load_report("broken.json")

    def test_missing_file_raises_report_error(self, loader):
        with pytest.raises(loader.ReportError):
            loader.load_report("does_not_exist.json")

    def test_path_traversal_rejected(self, loader):
        with pytest.raises(loader.ReportError):
            loader.load_report("../../etc/passwd")

    def test_path_traversal_with_subdir_neutralised(self, loader):
        """
        ../reports/127.0.0.1.json → os.path.basename → 127.0.0.1.json
        The directory component is stripped before any path resolution,
        so no escape occurs. The loader should load the file successfully.
        """
        report = loader.load_report("../reports/127.0.0.1.json")
        assert report["target"] == "127.0.0.1"

    def test_non_json_extension_rejected(self, loader):
        with pytest.raises(loader.ReportError):
            loader.load_report("127.0.0.1.txt")

    def test_empty_filename_rejected(self, loader):
        with pytest.raises(loader.ReportError):
            loader.load_report("")


# ---------------------------------------------------------------------------
# loader.py — compute_stats
# ---------------------------------------------------------------------------


class TestComputeStats:
    def test_counts_correct(self, loader):
        report = loader.load_report("127.0.0.1.json")
        stats = loader.compute_stats(report)
        assert stats["host_count"] == 1
        assert stats["port_count"] == 1
        assert stats["path_count"] == 2

    def test_empty_hosts(self, loader):
        report = {"hosts": []}
        stats = loader.compute_stats(report)
        assert stats == {"host_count": 0, "port_count": 0, "path_count": 0}


# ---------------------------------------------------------------------------
# Flask routes
# ---------------------------------------------------------------------------


class TestRoutes:
    def test_root_redirects(self, flask_client):
        resp = flask_client.get("/")
        assert resp.status_code in (301, 302)
        assert "/overview" in resp.headers.get("Location", "")

    def test_overview_200(self, flask_client):
        resp = flask_client.get("/overview?report=127.0.0.1.json")
        assert resp.status_code == 200
        data = resp.data.decode()
        assert "127.0.0.1" in data

    def test_hosts_200(self, flask_client):
        resp = flask_client.get("/hosts?report=127.0.0.1.json")
        assert resp.status_code == 200
        data = resp.data.decode()
        assert "127.0.0.1" in data

    def test_ports_200(self, flask_client):
        resp = flask_client.get("/ports?report=127.0.0.1.json")
        assert resp.status_code == 200
        data = resp.data.decode()
        assert "8000" in data
        assert "http" in data

    def test_web_200(self, flask_client):
        resp = flask_client.get("/web?report=127.0.0.1.json")
        assert resp.status_code == 200
        data = resp.data.decode()
        assert "admin" in data

    def test_subdomains_ip_target(self, flask_client):
        resp = flask_client.get("/subdomains?report=127.0.0.1.json")
        assert resp.status_code == 200
        data = resp.data.decode()
        assert "not applicable" in data.lower()

    def test_subdomains_domain_target(self, flask_client):
        resp = flask_client.get("/subdomains?report=example.com.json")
        assert resp.status_code == 200
        data = resp.data.decode()
        assert "not included" in data.lower() or "not available" in data.lower()

    def test_reports_index_200(self, flask_client):
        resp = flask_client.get("/reports")
        assert resp.status_code == 200
        data = resp.data.decode()
        assert "127.0.0.1.json" in data
        assert "example.com.json" in data

    def test_invalid_report_shows_error_not_500(self, flask_client):
        resp = flask_client.get("/overview?report=nonexistent.json")
        assert resp.status_code == 200          # error page, not 500
        data = resp.data.decode()
        assert "not found" in data.lower() or "error" in data.lower() or "wrong" in data.lower()

    def test_malformed_report_shows_error_not_500(self, flask_client):
        resp = flask_client.get("/overview?report=broken.json")
        assert resp.status_code == 200
        data = resp.data.decode()
        # Should contain some indication of the problem, not a raw traceback
        assert "traceback" not in data.lower()

    def test_path_traversal_in_route_rejected(self, flask_client):
        resp = flask_client.get("/overview?report=../../etc/passwd")
        assert resp.status_code == 200
        data = resp.data.decode()
        # Must not expose /etc/passwd contents; must show error page
        assert "root:" not in data

    def test_multiple_reports_listed(self, flask_client):
        resp = flask_client.get("/reports")
        data = resp.data.decode()
        assert "127.0.0.1.json" in data
        assert "example.com.json" in data

    def test_no_report_param_uses_latest(self, flask_client):
        """Calling /overview with no ?report= should still return 200."""
        resp = flask_client.get("/overview")
        assert resp.status_code == 200
