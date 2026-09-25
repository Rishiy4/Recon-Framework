"""
dashboard/loader.py

Responsible for:
- discovering available JSON report files
- validating a caller-supplied filename (path traversal prevention)
- loading and normalising report data for templates

This module never modifies reports or touches the recon engine.
"""

from __future__ import annotations

import json
import os
from ipaddress import ip_address
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Custom exception
# ---------------------------------------------------------------------------


class ReportError(Exception):
    """Raised when a report cannot be loaded or is structurally invalid."""


# ---------------------------------------------------------------------------
# Path helpers
# ---------------------------------------------------------------------------

# Resolve the reports directory relative to the project root (two levels up
# from this file:  dashboard/ → project root → reports/).
_HERE = Path(__file__).resolve().parent
REPORTS_DIR: Path = _HERE.parent / "reports"


def _validate_filename(filename: str) -> Path:
    """
    Accept only a bare basename that ends with .json and exists inside
    REPORTS_DIR.  Raises ReportError for anything else.
    """
    if not filename:
        raise ReportError("No report filename supplied.")

    # Strip any directory components the caller might have injected.
    safe_name = os.path.basename(filename)

    if not safe_name.endswith(".json"):
        raise ReportError(f"Invalid report filename: {safe_name!r}")

    candidate = REPORTS_DIR / safe_name

    # Resolve to catch symlinks that escape the directory.
    try:
        candidate = candidate.resolve()
    except OSError as exc:
        raise ReportError(f"Cannot resolve path: {exc}") from exc

    if not candidate.is_relative_to(REPORTS_DIR.resolve()):
        raise ReportError("Report path is outside the reports directory.")

    if not candidate.is_file():
        raise ReportError(f"Report not found: {safe_name!r}")

    return candidate


# ---------------------------------------------------------------------------
# Discovery
# ---------------------------------------------------------------------------


def list_reports() -> list[dict[str, str]]:
    """
    Return metadata for every *.json file in REPORTS_DIR.

    Each entry: {"filename": str, "target": str, "timestamp": str}

    Missing or unreadable files produce an entry with target="(unreadable)".
    """
    if not REPORTS_DIR.is_dir():
        return []

    entries: list[dict[str, str]] = []

    for p in sorted(REPORTS_DIR.glob("*.json")):
        entry: dict[str, str] = {"filename": p.name, "target": "", "timestamp": ""}
        try:
            raw = json.loads(p.read_text(encoding="utf-8"))
            entry["target"] = str(raw.get("target", ""))
            entry["timestamp"] = str(raw.get("timestamp", ""))
        except Exception:  # noqa: BLE001
            entry["target"] = "(unreadable)"
        entries.append(entry)

    return entries


def latest_report_filename() -> str | None:
    """Return the filename of the most-recently modified JSON report, or None."""
    if not REPORTS_DIR.is_dir():
        return None

    candidates = list(REPORTS_DIR.glob("*.json"))

    if not candidates:
        return None

    return max(candidates, key=lambda p: p.stat().st_mtime).name


# ---------------------------------------------------------------------------
# Loading + normalisation
# ---------------------------------------------------------------------------


def load_report(filename: str) -> dict[str, Any]:
    """
    Load, parse, and normalise a report.

    Returns a dict with the following keys guaranteed to exist:
        target          str
        timestamp       str
        target_type     "ip" | "domain"
        hosts           list[HostEntry]

    Where HostEntry = {
        "host":   str,
        "ports":  list[PortEntry],
        "paths":  list[PathEntry],
    }
    PortEntry  = {"port": int|str, "service": str, "product": str, "version": str}
    PathEntry  = {"url": str, "status": int|str}

    Raises ReportError on any problem.
    """
    path = _validate_filename(filename)

    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ReportError(f"Cannot read report file: {exc}") from exc

    try:
        raw: dict[str, Any] = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise ReportError(f"Malformed JSON in {filename!r}: {exc}") from exc

    if not isinstance(raw, dict):
        raise ReportError(f"Report {filename!r} is not a JSON object.")

    # --- target ---
    target = str(raw.get("target", ""))
    if not target:
        raise ReportError(f"Report {filename!r} is missing a 'target' field.")

    # --- target_type: derive from the target string ---
    target_type = _classify_target(target)

    # --- timestamp ---
    timestamp = str(raw.get("timestamp", ""))

    # --- hosts ---
    ports_block = raw.get("ports", {}) or {}
    dirs_block = raw.get("directories", {}) or {}

    if not isinstance(ports_block, dict):
        ports_block = {}
    if not isinstance(dirs_block, dict):
        dirs_block = {}

    # Collect all host keys across both blocks.
    all_hosts: set[str] = set(ports_block.keys()) | set(dirs_block.keys())

    hosts: list[dict[str, Any]] = []

    for host in sorted(all_hosts):
        ports = _normalise_ports(ports_block.get(host) or [])
        paths = _normalise_paths(dirs_block.get(host) or [])
        hosts.append({"host": host, "ports": ports, "paths": paths})

    return {
        "filename": filename,
        "target": target,
        "timestamp": timestamp,
        "target_type": target_type,
        "hosts": hosts,
    }


# ---------------------------------------------------------------------------
# Internal normalisation helpers
# ---------------------------------------------------------------------------


def _classify_target(target: str) -> str:
    """Return "ip" if target looks like an IPv4/IPv6 address, else "domain"."""
    # Strip port suffix like "localhost:8000" → "localhost"
    host_part = target.split(":")[0] if ":" in target else target
    try:
        ip_address(host_part)
        return "ip"
    except ValueError:
        return "domain"


def _normalise_ports(raw_ports: Any) -> list[dict[str, Any]]:
    """Ensure each port entry has the expected keys with safe defaults."""
    if not isinstance(raw_ports, list):
        return []

    normalised: list[dict[str, Any]] = []

    for entry in raw_ports:
        if not isinstance(entry, dict):
            continue
        normalised.append(
            {
                "port": entry.get("port", ""),
                "service": str(entry.get("service", "") or "").strip() or "unknown",
                "product": str(entry.get("product", "") or "").strip() or "—",
                "version": str(entry.get("version", "") or "").strip() or "—",
            }
        )

    return normalised


def _normalise_paths(raw_paths: Any) -> list[dict[str, Any]]:
    """Ensure each path entry has the expected keys with safe defaults."""
    if not isinstance(raw_paths, list):
        return []

    normalised: list[dict[str, Any]] = []

    for entry in raw_paths:
        if not isinstance(entry, dict):
            continue
        try:
            status = int(entry.get("status", 0))
        except (TypeError, ValueError):
            status = 0
        normalised.append(
            {
                "url": str(entry.get("url", "") or ""),
                "status": status,
                "status_class": _status_class(status),
            }
        )

    return normalised


def _status_class(status: int) -> str:
    """Map an HTTP status code to a CSS badge class name."""
    if 200 <= status < 300:
        return "status-2xx"
    if 300 <= status < 400:
        return "status-3xx"
    if status == 403:
        return "status-403"
    if 400 <= status < 500:
        return "status-4xx"
    if status >= 500:
        return "status-5xx"
    return "status-unknown"


# ---------------------------------------------------------------------------
# Aggregates (used by overview)
# ---------------------------------------------------------------------------


def compute_stats(report: dict[str, Any]) -> dict[str, int]:
    """Derive summary statistics from a normalised report dict."""
    hosts = report.get("hosts", [])
    total_ports = sum(len(h["ports"]) for h in hosts)
    total_paths = sum(len(h["paths"]) for h in hosts)
    return {
        "host_count": len(hosts),
        "port_count": total_ports,
        "path_count": total_paths,
    }
