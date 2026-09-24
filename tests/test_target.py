import pytest

from recon.target import Target, TargetType


def test_parse_domain():
    target = Target.parse("example.com")

    assert target.host == "example.com"
    assert target.target_type == TargetType.DOMAIN
    assert target.is_domain
    assert not target.is_ip


def test_parse_ipv4():
    target = Target.parse("127.0.0.1")

    assert target.host == "127.0.0.1"
    assert target.target_type == TargetType.IPV4
    assert target.is_ip
    assert not target.is_domain


def test_parse_ipv6():
    target = Target.parse("2001:db8::1")

    assert target.host == "2001:db8::1"
    assert target.target_type == TargetType.IPV6
    assert target.is_ip


def test_parse_url():
    target = Target.parse("https://example.com:8443")

    assert target.host == "example.com"
    assert target.target_type == TargetType.DOMAIN
    assert target.scheme == "https"
    assert target.port == 8443


def test_parse_empty_target():
    with pytest.raises(ValueError):
        Target.parse("")


def test_ipv4_is_not_domain():
    target = Target.parse("192.168.1.10")

    assert not target.is_domain
    assert target.is_ip
