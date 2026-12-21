"""Shared pytest fixtures for Sentinel."""

from io import StringIO

import pytest

from rich.console import Console

from sentinel.ui import dashboard


# ========================================
# CONSOLE FIXTURES
# ========================================


@pytest.fixture
def mock_console() -> Console:
    """Create a simulated terminal for rendering tests."""

    return Console(
        file=StringIO(),
        width=160,
        color_system=None,
    )


# ========================================
# SYSTEM INFORMATION FIXTURES
# ========================================


@pytest.fixture
def mock_system_data(monkeypatch: pytest.MonkeyPatch) -> None:
    """Simulate system information for dashboard tests."""

    # Operating system information
    monkeypatch.setattr(
        dashboard,
        "get_system_info",
        lambda: {
            "os": "Fedora Linux 44",
            "kernel": "6.12.0",
            "architecture": "x86_64",
            "uptime": "5d 2h 30m",
        },
    )

    # Processor information
    monkeypatch.setattr(
        dashboard,
        "get_cpu_info",
        lambda: {
            "model": "AMD Ryzen AI 7 350",
            "physical_cores": 8,
            "logical_cores": 16,
            "current_frequency_ghz": 2.5,
            "max_frequency_ghz": 5.09,
            "usage_percent": 25.0,
            "per_cpu_usage": [25.0] * 16,
        },
    )

    # Physical memory
    monkeypatch.setattr(
        dashboard,
        "get_memory_info",
        lambda: {
            "total_gib": 32.0,
            "used_gib": 8.0,
            "available_gib": 24.0,
            "free_gib": 16.0,
            "usage_percent": 25.0,
        },
    )

    # Swap memory
    monkeypatch.setattr(
        dashboard,
        "get_swap_info",
        lambda: {
            "total_gib": 8.0,
            "used_gib": 2.0,
            "free_gib": 6.0,
            "usage_percent": 25.0,
        },
    )

    # Disk information
    monkeypatch.setattr(
        dashboard,
        "get_disk_info",
        lambda: {
            "total_gib": 1000.0,
            "used_gib": 400.0,
            "free_gib": 600.0,
            "usage_percent": 40.0,
        },
    )

    # Battery information
    monkeypatch.setattr(
        dashboard,
        "get_battery_info",
        lambda: {
            "percent": 85.0,
            "power_plugged": True,
            "status": "Charging",
            "time_remaining": None,
            "health_percent": 95.0,
            "cycle_count": 100,
            "technology": "Li-poly",
        },
    )

    # Network interfaces
    monkeypatch.setattr(
        dashboard,
        "get_network_info",
        lambda: {
            "eth0": {
                "is_up": True,
                "ipv4": [
                    {
                        "address": "192.0.2.10",
                        "netmask": "255.255.255.0",
                    }
                ],
                "ipv6": [],
                "mac_address": "02:00:00:00:00:01",
                "speed_mbps": 1000,
                "mtu": 1500,
            }
        },
    )

    # Network traffic
    monkeypatch.setattr(
        dashboard,
        "get_network_traffic",
        lambda: {
            "eth0": {
                "bytes_sent": 1024,
                "bytes_received": 2048,
                "packets_sent": 10,
                "packets_received": 20,
                "errors_in": 0,
                "errors_out": 0,
                "dropped_in": 0,
                "dropped_out": 0,
            }
        },
    )
