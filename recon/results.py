from dataclasses import dataclass, field
from datetime import datetime

from recon.target import Target


@dataclass
class PortResult:
    port: int
    service: str
    product: str
    version: str


@dataclass
class PathResult:
    url: str
    status: int


@dataclass
class HostResult:
    host: str
    ports: list[PortResult] = field(default_factory=list)
    paths: list[PathResult] = field(default_factory=list)


@dataclass
class ScanResult:
    target: Target
    started_at: datetime
    duration: float = 0.0

    subdomains: list[str] = field(default_factory=list)
    live_targets: list[str] = field(default_factory=list)
    dead_subdomains: int = 0

    hosts: list[HostResult] = field(default_factory=list)
