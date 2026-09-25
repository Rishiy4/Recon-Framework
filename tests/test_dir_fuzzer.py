from recon.dir_fuzzer import check_path
from recon.target import Target


class FakeResponse:
    def __init__(self, status_code):
        self.status_code = status_code


def test_check_path_uses_target_port(monkeypatch):
    requested_urls = []

    def fake_get(url, headers, timeout):
        requested_urls.append(url)
        return FakeResponse(200)

    monkeypatch.setattr(
        "recon.dir_fuzzer.requests.get",
        fake_get,
    )

    target = Target.parse("http://127.0.0.1:8000")

    result = check_path(target, "admin", "")

    assert requested_urls == ["http://127.0.0.1:8000/admin"]

    assert result == {
        "url": "http://127.0.0.1:8000/admin",
        "status": 200,
    }
