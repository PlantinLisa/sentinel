"""Render a Sentinel dashboard using simulated demonstration data."""

import argparse

from unittest.mock import patch

from rich.console import Console

from sentinel.ui import dashboard


# ========================================
# DEMONSTRATION DATA
# ========================================

SYSTEM = {
    "os": "Fedora Linux 44 (Workstation Edition)",
    "kernel": "6.12.0-demo",
    "architecture": "x86_64",
    "uptime": "5d 12h 34m",
}

CPU = {
    "model": "AMD Ryzen AI 7 350",
    "physical_cores": 8,
    "logical_cores": 16,
    "current_frequency_ghz": 3.42,
    "max_frequency_ghz": 5.09,
    "usage_percent": 32.5,
    "per_cpu_usage": [32.5] * 16,
}

MEMORY = {
    "total_gib": 32.0,
    "used_gib": 14.72,
    "available_gib": 17.28,
    "free_gib": 10.0,
    "usage_percent": 46.0,
}

SWAP = {
    "total_gib": 8.0,
    "used_gib": 1.2,
    "free_gib": 6.8,
    "usage_percent": 15.0,
}

DISK = {
    "total_gib": 1000.0,
    "used_gib": 684.0,
    "free_gib": 316.0,
    "usage_percent": 68.4,
}

BATTERY = {
    "percent": 85.0,
    "power_plugged": False,
    "status": "Discharging",
    "time_remaining": "6h 42m",
    "health_percent": 98.5,
    "cycle_count": 42,
    "technology": "Li-poly",
}

NETWORK = {
    "lo": {
        "is_up": True,
        "ipv4": [{"address": "127.0.0.1"}],
    },
    "wlan0": {
        "is_up": True,
        "ipv4": [{"address": "192.0.2.10"}],
    },
    "eth0": {
        "is_up": False,
        "ipv4": [],
    },
    "tun0": {
        "is_up": True,
        "ipv4": [{"address": "198.51.100.5"}],
    },
    "vmnet1": {
        "is_up": True,
        "ipv4": [{"address": "203.0.113.1"}],
    },
}

TRAFFIC = {
    "lo": {
        "bytes_sent": 31457280,
        "bytes_received": 31457280,
    },
    "wlan0": {
        "bytes_sent": 2147483648,
        "bytes_received": 8589934592,
    },
    "eth0": {
        "bytes_sent": 0,
        "bytes_received": 0,
    },
    "tun0": {
        "bytes_sent": 52428800,
        "bytes_received": 209715200,
    },
    "vmnet1": {
        "bytes_sent": 10485760,
        "bytes_received": 5242880,
    },
}

SPEEDS = {
    "lo": {"upload": 0.0, "download": 0.0},
    "wlan0": {"upload": 524288.0, "download": 5242880.0},
    "eth0": {"upload": 0.0, "download": 0.0},
    "tun0": {"upload": 15360.0, "download": 819200.0},
    "vmnet1": {"upload": 2048.0, "download": 4096.0},
}


# ========================================
# DEMONSTRATION DASHBOARD
# ========================================


def main() -> None:
    """Render the dashboard using simulated system information."""

    parser = argparse.ArgumentParser(
        description="Render a Sentinel demonstration dashboard."
    )

    parser.add_argument(
        "--speed",
        action="store_true",
        help="Display simulated live network speeds.",
    )

    args = parser.parse_args()

    console = Console()

    # Replace real system information with demonstration data
    with (
        patch.object(dashboard, "get_system_info", return_value=SYSTEM),
        patch.object(dashboard, "get_cpu_info", return_value=CPU),
        patch.object(dashboard, "get_memory_info", return_value=MEMORY),
        patch.object(dashboard, "get_swap_info", return_value=SWAP),
        patch.object(dashboard, "get_disk_info", return_value=DISK),
        patch.object(dashboard, "get_battery_info", return_value=BATTERY),
        patch.object(dashboard, "get_network_info", return_value=NETWORK),
        patch.object(dashboard, "get_network_traffic", return_value=TRAFFIC),
    ):
        console.clear()
        console.print()

        console.print(
            dashboard.create_dashboard(
                console,
                speeds=SPEEDS if args.speed else None,
            )
        )

        console.print()
        console.print(
            "[dim]Demonstration Mode — Simulated Data[/dim]",
            justify="center",
        )

        # Keep the terminal open for screenshots
        try:
            input()
        except (KeyboardInterrupt, EOFError):
            pass


if __name__ == "__main__":
    main()
