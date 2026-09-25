"""
dashboard/app.py

Flask application for the Recon Framework dashboard.

Responsibilities:
- route definitions
- request handling
- delegating all report I/O to loader.py
- rendering templates

This module does NOT perform scans, modify reports, or touch the recon engine.
"""

from __future__ import annotations

from pathlib import Path

from flask import Flask, redirect, render_template, request, url_for

from dashboard.loader import (
    ReportError,
    compute_stats,
    latest_report_filename,
    list_reports,
    load_report,
)

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------

_HERE = Path(__file__).resolve().parent

app = Flask(
    __name__,
    template_folder=str(_HERE / "templates"),
    static_folder=str(_HERE / "static"),
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _resolve_report(request_args: dict) -> tuple[str | None, dict | None, str | None]:
    """
    Pick and load a report based on the ?report= query parameter.

    Returns (filename, report_dict, error_message).
    Exactly one of report_dict or error_message will be None.
    """
    filename = request_args.get("report", "").strip()

    if not filename:
        filename = latest_report_filename() or ""

    if not filename:
        return None, None, "No reports found in the reports directory."

    try:
        report = load_report(filename)
        return filename, report, None
    except ReportError as exc:
        return filename, None, str(exc)


def _available_reports() -> list[dict]:
    return list_reports()


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.route("/")
def root():
    return redirect(url_for("overview"))


@app.route("/overview")
def overview():
    reports = _available_reports()
    filename, report, error = _resolve_report(request.args)

    if error:
        return render_template(
            "error.html",
            error=error,
            reports=reports,
            active="overview",
        )

    stats = compute_stats(report)

    return render_template(
        "index.html",
        report=report,
        stats=stats,
        reports=reports,
        selected=filename,
        active="overview",
    )


@app.route("/hosts")
def hosts():
    reports = _available_reports()
    filename, report, error = _resolve_report(request.args)

    if error:
        return render_template(
            "error.html",
            error=error,
            reports=reports,
            active="hosts",
        )

    return render_template(
        "hosts.html",
        report=report,
        reports=reports,
        selected=filename,
        active="hosts",
    )


@app.route("/ports")
def ports():
    reports = _available_reports()
    filename, report, error = _resolve_report(request.args)

    if error:
        return render_template(
            "error.html",
            error=error,
            reports=reports,
            active="ports",
        )

    # Flatten ports across all hosts for the table view
    flat_ports = []
    for host_entry in report.get("hosts", []):
        for port_entry in host_entry["ports"]:
            flat_ports.append(
                {
                    "host": host_entry["host"],
                    "port": port_entry["port"],
                    "service": port_entry["service"],
                    "product": port_entry["product"],
                    "version": port_entry["version"],
                }
            )

    return render_template(
        "ports.html",
        report=report,
        flat_ports=flat_ports,
        reports=reports,
        selected=filename,
        active="ports",
    )


@app.route("/web")
def web():
    reports = _available_reports()
    filename, report, error = _resolve_report(request.args)

    if error:
        return render_template(
            "error.html",
            error=error,
            reports=reports,
            active="web",
        )

    # Flatten paths across all hosts
    flat_paths = []
    for host_entry in report.get("hosts", []):
        for path_entry in host_entry["paths"]:
            flat_paths.append(
                {
                    "host": host_entry["host"],
                    "url": path_entry["url"],
                    "status": path_entry["status"],
                    "status_class": path_entry["status_class"],
                }
            )

    return render_template(
        "web.html",
        report=report,
        flat_paths=flat_paths,
        reports=reports,
        selected=filename,
        active="web",
    )


@app.route("/subdomains")
def subdomains():
    reports = _available_reports()
    filename, report, error = _resolve_report(request.args)

    if error:
        return render_template(
            "error.html",
            error=error,
            reports=reports,
            active="subdomains",
        )

    return render_template(
        "subdomains.html",
        report=report,
        reports=reports,
        selected=filename,
        active="subdomains",
    )


@app.route("/reports")
def reports_index():
    reports = _available_reports()
    filename, report, _ = _resolve_report(request.args)

    return render_template(
        "reports.html",
        reports=reports,
        selected=filename,
        report=report,
        active="reports",
    )


# ---------------------------------------------------------------------------
# Error pages
# ---------------------------------------------------------------------------


@app.errorhandler(404)
def not_found(exc):
    return (
        render_template(
            "error.html",
            error="Page not found.",
            reports=_available_reports(),
            active="",
        ),
        404,
    )


@app.errorhandler(500)
def server_error(exc):
    return (
        render_template(
            "error.html",
            error="An internal server error occurred.",
            reports=_available_reports(),
            active="",
        ),
        500,
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False)
