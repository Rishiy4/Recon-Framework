from dataclasses import dataclass
from enum import Enum
from ipaddress import ip_address
from urllib.parse import urlparse


class TargetType(str, Enum):
    DOMAIN = "domain"
    IPV4 = "ipv4"
    IPV6 = "ipv6"


@dataclass(frozen=True)
class Target:
    host: str
    target_type: TargetType
    scheme: str | None = None
    port: int | None = None

    @classmethod
    def parse(cls, value: str) -> "Target":
        value = value.strip()

        if not value:
            raise ValueError("Target cannot be empty")

        # Try to interpret the complete input as an IP address first.
        # This is important for raw IPv6 addresses.
        try:
            ip = ip_address(value)

            target_type = TargetType.IPV4 if ip.version == 4 else TargetType.IPV6

            return cls(
                host=str(ip),
                target_type=target_type,
            )

        except ValueError:
            pass

        # For domains and URLs, provide a scheme-relative input
        # when the user did not specify a scheme.
        parsed = urlparse(value if "://" in value else f"//{value}")

        host = parsed.hostname

        if not host:
            raise ValueError(f"Invalid target: {value}")

        try:
            ip = ip_address(host)
            target_type = TargetType.IPV4 if ip.version == 4 else TargetType.IPV6
        except ValueError:
            target_type = TargetType.DOMAIN

        return cls(
            host=host,
            target_type=target_type,
            scheme=parsed.scheme or None,
            port=parsed.port,
        )

    @property
    def is_ip(self) -> bool:
        return self.target_type in {
            TargetType.IPV4,
            TargetType.IPV6,
        }

    @property
    def is_domain(self) -> bool:
        return self.target_type == TargetType.DOMAIN

    @property
    def base_url(self) -> str:
        scheme = self.scheme or "http"

        host = self.host

        if self.target_type == TargetType.IPV6:
            host = f"[{host}]"

        if self.port is not None:
            return f"{scheme}://{host}:{self.port}"

        return f"{scheme}://{host}"
