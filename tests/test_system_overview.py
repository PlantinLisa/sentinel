"""Unit tests for the Sentinel system overview module."""

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from sentinel.modules.system_overview import (
    get_os_name,
    get_uptime,
    get_system_info,
    get_cpu_model,
    get_cpu_frequency,
    get_cpu_info,
    bytes_to_gib,
    get_memory_info,
    get_swap_info,
    get_disk_info,
    format_battery_time,
    calculate_network_speed,
    get_battery_info,
    get_battery_health,
    read_system_file,
    read_system_int,
)


# ========================================
# BYTE CONVERSION TESTS
# ========================================


def test_bytes_to_gib_zero() -> None:
    """Verify that zero bytes returns zero GiB."""

    assert bytes_to_gib(0) == 0.0


def test_bytes_to_gib_one_gib() -> None:
    """Verify conversion of exactly one GiB."""

    assert bytes_to_gib(1073741824) == 1.0


def test_bytes_to_gib_multiple_gib() -> None:
    """Verify conversion of multiple GiB."""

    assert bytes_to_gib(8589934592) == 8.0


def test_bytes_to_gib_fraction() -> None:
    """Verify conversion of fractional GiB values."""

    assert bytes_to_gib(536870912) == 0.5


# ========================================
# BATTERY TIME TESTS
# ========================================


@pytest.mark.parametrize(
    "seconds, expected",
    [
        (0, "0h 0m"),
        (60, "0h 1m"),
        (3600, "1h 0m"),
        (5400, "1h 30m"),
        (7200, "2h 0m"),
        (86400, "24h 0m"),
        (-1, None),
        (-2, None),
    ],
)
def test_format_battery_time(
    seconds: int,
    expected: str | None,
) -> None:
    """Verify battery time formatting for different inputs."""

    assert format_battery_time(seconds) == expected


# ========================================
# NETWORK SPEED TESTS
# ========================================


def test_network_speed_calculation() -> None:
    """Verify upload and download speed calculations."""

    previous = {
        "eth0": {
            "bytes_sent": 1000,
            "bytes_received": 2000,
        }
    }

    current = {
        "eth0": {
            "bytes_sent": 3000,
            "bytes_received": 6000,
        }
    }

    result = calculate_network_speed(
        previous,
        current,
        2.0,
    )

    assert result["eth0"]["upload"] == 1000.0
    assert result["eth0"]["download"] == 2000.0


def test_network_speed_zero_elapsed() -> None:
    """Verify that zero elapsed time is handled safely."""

    previous = {
        "eth0": {
            "bytes_sent": 1000,
            "bytes_received": 2000,
        }
    }

    result = calculate_network_speed(
        previous,
        previous,
        0.0,
    )

    assert result == {}


def test_network_speed_counter_reset() -> None:
    """Verify that reset traffic counters are ignored."""

    previous = {
        "eth0": {
            "bytes_sent": 5000,
            "bytes_received": 8000,
        }
    }

    current = {
        "eth0": {
            "bytes_sent": 100,
            "bytes_received": 200,
        }
    }

    result = calculate_network_speed(
        previous,
        current,
        1.0,
    )

    assert result == {}


def test_network_speed_new_interface() -> None:
    """Verify that newly detected interfaces are skipped."""

    current = {
        "eth0": {
            "bytes_sent": 500,
            "bytes_received": 1000,
        }
    }

    result = calculate_network_speed(
        {},
        current,
        1.0,
    )

    assert result == {}


def test_network_speed_no_traffic() -> None:
    """Verify that an idle interface reports zero speed."""

    traffic = {
        "eth0": {
            "bytes_sent": 1000,
            "bytes_received": 2000,
        }
    }

    result = calculate_network_speed(
        traffic,
        traffic,
        1.0,
    )

    assert result["eth0"]["upload"] == 0.0
    assert result["eth0"]["download"] == 0.0


# ========================================
# BATTERY MOCK TESTS
# ========================================


def test_battery_not_detected() -> None:
    """Verify behavior when no battery is detected."""

    with (
        patch(
            "sentinel.modules.system_overview.psutil.sensors_battery",
            return_value=None,
        ),
        patch(
            "sentinel.modules.system_overview.get_battery_path",
            return_value=None,
        ),
    ):
        result = get_battery_info()

    assert result is None


def test_battery_discharging() -> None:
    """Verify battery information while running on battery power."""

    # Simulate a battery with 75 percent remaining
    mock_battery = SimpleNamespace(
        percent=75.0,
        power_plugged=False,
        secsleft=7200,
    )

    with (
        patch(
            "sentinel.modules.system_overview.psutil.sensors_battery",
            return_value=mock_battery,
        ),
        patch(
            "sentinel.modules.system_overview.get_battery_path",
            return_value=None,
        ),
    ):
        result = get_battery_info()

    assert result is not None
    assert result["percent"] == 75.0
    assert result["power_plugged"] is False
    assert result["time_remaining"] == "2h 0m"


def test_battery_fully_charged() -> None:
    """Verify battery information when connected to AC power."""

    mock_battery = SimpleNamespace(
        percent=100.0,
        power_plugged=True,
        secsleft=-2,
    )

    with (
        patch(
            "sentinel.modules.system_overview.psutil.sensors_battery",
            return_value=mock_battery,
        ),
        patch(
            "sentinel.modules.system_overview.get_battery_path",
            return_value=None,
        ),
    ):
        result = get_battery_info()

    assert result is not None
    assert result["percent"] == 100.0
    assert result["power_plugged"] is True
    assert result["time_remaining"] is None


def test_battery_sensor_error() -> None:
    """Verify graceful handling of battery sensor errors."""

    with (
        patch(
            "sentinel.modules.system_overview.psutil.sensors_battery",
            side_effect=OSError("Sensor unavailable"),
        ),
        patch(
            "sentinel.modules.system_overview.get_battery_path",
            return_value=None,
        ),
    ):
        result = get_battery_info()

    assert result is None


# ========================================
# BATTERY HEALTH TESTS
# ========================================


def test_battery_health(tmp_path: Path) -> None:
    """Verify battery health calculation using energy values."""

    # Simulate battery capacity files
    (tmp_path / "energy_full").write_text(
        "63000000",
        encoding="utf-8",
    )

    (tmp_path / "energy_full_design").write_text(
        "70000000",
        encoding="utf-8",
    )

    result = get_battery_health(tmp_path)

    assert result == 90.0


def test_battery_health_charge_fallback(tmp_path: Path) -> None:
    """Verify support for charge-based battery information."""

    (tmp_path / "charge_full").write_text(
        "4000",
        encoding="utf-8",
    )

    (tmp_path / "charge_full_design").write_text(
        "5000",
        encoding="utf-8",
    )

    result = get_battery_health(tmp_path)

    assert result == 80.0


def test_battery_health_zero_design(tmp_path: Path) -> None:
    """Verify that zero design capacity is handled safely."""

    (tmp_path / "energy_full").write_text(
        "63000000",
        encoding="utf-8",
    )

    (tmp_path / "energy_full_design").write_text(
        "0",
        encoding="utf-8",
    )

    result = get_battery_health(tmp_path)

    assert result is None


def test_battery_health_missing_files(tmp_path: Path) -> None:
    """Verify behavior when battery capacity files are missing."""

    result = get_battery_health(tmp_path)

    assert result is None


# ========================================
# SYSTEM FILE TESTS
# ========================================


def test_read_system_file_valid(tmp_path: Path) -> None:
    """Verify that surrounding whitespace is removed."""

    file = tmp_path / "status"

    file.write_text("  Charging\n", encoding="utf-8")

    assert read_system_file(file) == "Charging"


def test_read_system_file_missing(tmp_path: Path) -> None:
    """Verify that missing files are handled safely."""

    file = tmp_path / "missing"

    assert read_system_file(file) is None


def test_read_system_file_empty(tmp_path: Path) -> None:
    """Verify that empty files return None."""

    file = tmp_path / "empty"

    file.write_text("", encoding="utf-8")

    assert read_system_file(file) is None


def test_read_system_int_valid(tmp_path: Path) -> None:
    """Verify conversion of valid integer values."""

    file = tmp_path / "capacity"

    file.write_text("85\n", encoding="utf-8")

    assert read_system_int(file) == 85


def test_read_system_int_invalid(tmp_path: Path) -> None:
    """Verify that invalid integer values are rejected."""

    file = tmp_path / "capacity"

    file.write_text("invalid", encoding="utf-8")

    assert read_system_int(file) is None


def test_read_system_int_missing(tmp_path: Path) -> None:
    """Verify handling of missing integer files."""

    file = tmp_path / "missing"

    assert read_system_int(file) is None


# ========================================
# OPERATING SYSTEM TESTS
# ========================================


def test_get_os_name() -> None:
    """Verify Linux distribution detection."""

    mock_os = {"PRETTY_NAME": "Fedora Linux 44"}

    with patch(
        "sentinel.modules.system_overview.platform.freedesktop_os_release",
        return_value=mock_os,
    ):
        result = get_os_name()

    assert result == "Fedora Linux 44"


def test_get_os_name_missing_key() -> None:
    """Verify fallback when PRETTY_NAME is missing."""

    with patch(
        "sentinel.modules.system_overview.platform.freedesktop_os_release",
        return_value={},
    ):
        result = get_os_name()

    assert result == "Unknown Linux Distribution"


def test_get_os_name_error() -> None:
    """Verify fallback when OS information is inaccessible."""

    with (
        patch(
            "sentinel.modules.system_overview.platform.freedesktop_os_release",
            side_effect=OSError,
        ),
        patch(
            "sentinel.modules.system_overview.platform.system",
            return_value="Linux",
        ),
    ):
        result = get_os_name()

    assert result == "Linux"


# ========================================
# UPTIME TESTS
# ========================================


@pytest.mark.parametrize(
    "elapsed, expected",
    [
        (0, "0d 0h 0m"),
        (60, "0d 0h 1m"),
        (3600, "0d 1h 0m"),
        (86400, "1d 0h 0m"),
        (90060, "1d 1h 1m"),
        (172800, "2d 0h 0m"),
        (-100, "0d 0h 0m"),
    ],
)
def test_get_uptime(
    elapsed: int,
    expected: str,
) -> None:
    """Verify uptime calculation and formatting."""

    with (
        patch(
            "sentinel.modules.system_overview.time.time",
            return_value=1000000 + elapsed,
        ),
        patch(
            "sentinel.modules.system_overview.psutil.boot_time",
            return_value=1000000,
        ),
    ):
        result = get_uptime()

    assert result == expected


# ========================================
# SYSTEM INFORMATION TESTS
# ========================================


def test_get_system_info() -> None:
    """Verify the complete system information dictionary."""

    with (
        patch(
            "sentinel.modules.system_overview.get_os_name",
            return_value="Fedora Linux",
        ),
        patch(
            "sentinel.modules.system_overview.platform.release",
            return_value="6.12.0",
        ),
        patch(
            "sentinel.modules.system_overview.platform.machine",
            return_value="x86_64",
        ),
        patch(
            "sentinel.modules.system_overview.get_uptime",
            return_value="5d 2h 30m",
        ),
    ):
        result = get_system_info()

    assert result == {
        "os": "Fedora Linux",
        "kernel": "6.12.0",
        "architecture": "x86_64",
        "uptime": "5d 2h 30m",
    }


# ========================================
# CPU TESTS
# ========================================


def test_cpu_model_missing_file() -> None:
    """Verify behavior when CPU information is inaccessible."""

    with patch(
        "sentinel.modules.system_overview.Path.open",
        side_effect=OSError,
    ):
        result = get_cpu_model()

    assert result == "Unknown"


def test_cpu_frequency() -> None:
    """Verify average current and highest maximum frequency."""

    frequencies = [
        SimpleNamespace(current=2000, max=5090),
        SimpleNamespace(current=3000, max=3506),
        SimpleNamespace(current=2000, max=5090),
        SimpleNamespace(current=3000, max=3506),
    ]

    with patch(
        "sentinel.modules.system_overview.psutil.cpu_freq",
        return_value=frequencies,
    ):
        result = get_cpu_frequency()

    assert result["current"] == 2.5
    assert result["maximum"] == 5.09


def test_cpu_frequency_unavailable() -> None:
    """Verify behavior when CPU frequency is unavailable."""

    with patch(
        "sentinel.modules.system_overview.psutil.cpu_freq",
        return_value=[],
    ):
        result = get_cpu_frequency()

    assert result == {
        "current": None,
        "maximum": None,
    }


def test_cpu_frequency_error() -> None:
    """Verify CPU frequency error handling."""

    with patch(
        "sentinel.modules.system_overview.psutil.cpu_freq",
        side_effect=OSError,
    ):
        result = get_cpu_frequency()

    assert result["current"] is None
    assert result["maximum"] is None


def test_cpu_frequency_zero_maximum() -> None:
    """Verify handling of an unknown maximum frequency."""

    frequencies = [
        SimpleNamespace(current=2500, max=0),
    ]

    with patch(
        "sentinel.modules.system_overview.psutil.cpu_freq",
        return_value=frequencies,
    ):
        result = get_cpu_frequency()

    assert result["current"] == 2.5
    assert result["maximum"] is None


def test_get_cpu_info() -> None:
    """Verify complete CPU information collection."""

    frequency = {
        "current": 2.5,
        "maximum": 5.09,
    }

    with (
        patch(
            "sentinel.modules.system_overview.get_cpu_model",
            return_value="AMD Ryzen AI 7 350",
        ),
        patch(
            "sentinel.modules.system_overview.get_cpu_frequency",
            return_value=frequency,
        ),
        patch(
            "sentinel.modules.system_overview.psutil.cpu_count",
            side_effect=[8, 16],
        ),
        patch(
            "sentinel.modules.system_overview.psutil.cpu_percent",
            side_effect=[25.0, [25.0] * 16],
        ),
    ):
        result = get_cpu_info()

    assert result["model"] == "AMD Ryzen AI 7 350"
    assert result["physical_cores"] == 8
    assert result["logical_cores"] == 16
    assert result["current_frequency_ghz"] == 2.5
    assert result["max_frequency_ghz"] == 5.09
    assert result["usage_percent"] == 25.0
    assert result["per_cpu_usage"] == [25.0] * 16


# ========================================
# MEMORY TESTS
# ========================================


def test_get_memory_info() -> None:
    """Verify physical memory calculations."""

    gib = 1024**3

    memory = SimpleNamespace(
        total=32 * gib,
        available=24 * gib,
        free=16 * gib,
        percent=25.0,
    )

    with patch(
        "sentinel.modules.system_overview.psutil.virtual_memory",
        return_value=memory,
    ):
        result = get_memory_info()

    assert result["total_gib"] == 32.0
    assert result["used_gib"] == 8.0
    assert result["available_gib"] == 24.0
    assert result["free_gib"] == 16.0
    assert result["usage_percent"] == 25.0


def test_get_swap_info() -> None:
    """Verify swap memory calculations."""

    gib = 1024**3

    swap = SimpleNamespace(
        total=8 * gib,
        used=2 * gib,
        free=6 * gib,
        percent=25.0,
    )

    with patch(
        "sentinel.modules.system_overview.psutil.swap_memory",
        return_value=swap,
    ):
        result = get_swap_info()

    assert result["total_gib"] == 8.0
    assert result["used_gib"] == 2.0
    assert result["free_gib"] == 6.0
    assert result["usage_percent"] == 25.0


# ========================================
# DISK TESTS
# ========================================


def test_get_disk_info() -> None:
    """Verify disk usage calculations."""

    gib = 1024**3

    disk = SimpleNamespace(
        total=1000 * gib,
        used=400 * gib,
        free=600 * gib,
        percent=40.0,
    )

    with patch(
        "sentinel.modules.system_overview.psutil.disk_usage",
        return_value=disk,
    ):
        result = get_disk_info()

    assert result["total_gib"] == 1000.0
    assert result["used_gib"] == 400.0
    assert result["free_gib"] == 600.0
    assert result["usage_percent"] == 40.0


def test_disk_access_error() -> None:
    """Verify behavior when disk information is inaccessible."""

    with patch(
        "sentinel.modules.system_overview.psutil.disk_usage",
        side_effect=PermissionError,
    ):
        result = get_disk_info()

    assert result == {
        "total_gib": None,
        "used_gib": None,
        "free_gib": None,
        "usage_percent": None,
    }
