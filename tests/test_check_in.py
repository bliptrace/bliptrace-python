import json

from bliptrace import Client, Config, Transport, UrllibTransport


class Scripted(UrllibTransport):
    """Answers with the given statuses; no network, no waiting."""

    def __init__(self, *statuses):
        super().__init__()
        self.statuses = list(statuses)
        self.calls = []

    def _attempt(self, url, body, key, timeout):
        self.calls.append((url, json.loads(body), key))
        return self.statuses.pop(0), None

    def _sleep_ms(self, ms):
        pass


def test_sends_one_device_and_reports_success():
    t = Scripted(202)
    client = Client(Config(key="k", endpoint="http://api/"), t)
    assert client.check_in("pi-1", battery_pct=81, uptime_s=5) is True

    url, payload, key = t.calls[0]
    device = payload["devices"][0]
    assert (url, key) == ("http://api/devices", "k")
    assert (device["id"], device["battery_pct"], device["uptime_s"]) == ("pi-1", 81, 5)


def test_retries_then_reports_failure_without_raising():
    t = Scripted(503, 503, 503)
    assert Client(Config(key="k"), t).check_in("pi-1") is False
    assert len(t.calls) == 3
    assert Client(Config(key="k"), Scripted(400)).check_in("bad id") is False
    assert Client(Config(key="k"), Scripted()).check_in("pi-1", name=object()) is False


def test_sends_nothing_when_disabled_or_without_a_key():
    for config in (Config(), Config(key="k", enabled=False)):
        t = Scripted(202)
        assert Client(config, t).check_in("pi-1") is False
        assert t.calls == []


def test_older_custom_transports_still_work():
    class Old(Transport):
        def send(self, endpoint, key, envelope, timeout):
            pass

    assert Client(Config(key="k"), Old()).check_in("pi-1") is False
