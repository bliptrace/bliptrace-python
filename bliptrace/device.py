"""Health readings of the machine this runs on. Linux only; elsewhere they are left out."""

from __future__ import annotations

import os
from typing import Any, Callable, Dict


def _read(path: str) -> str:
    with open(path, encoding="ascii", errors="ignore") as f:
        return f.read()


def _uptime() -> int:
    return int(float(_read("/proc/uptime").split()[0]))


def _temperature() -> float:
    return round(int(_read("/sys/class/thermal/thermal_zone0/temp")) / 1000, 1)


def _memory() -> float:
    rows = dict(line.split(":", 1) for line in _read("/proc/meminfo").splitlines())
    return round(
        100 * int(rows["MemAvailable"].split()[0]) / int(rows["MemTotal"].split()[0]), 1
    )


def _disk() -> float:
    s = os.statvfs("/")
    return round(100 * s.f_bavail / s.f_blocks, 1)


def device_readings() -> Dict[str, Any]:
    """Whatever this machine can tell; a reading that fails is skipped."""
    sources: Dict[str, Callable[[], Any]] = {
        "uptime_s": _uptime,
        "temp_c": _temperature,
        "mem_free_pct": _memory,
        "disk_free_pct": _disk,
    }
    out: Dict[str, Any] = {}
    for name, read in sources.items():
        try:
            out[name] = read()
        except Exception:
            pass
    return out
