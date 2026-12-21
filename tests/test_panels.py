"""Unit tests for Sentinel dashboard panels."""

from io import StringIO

import pytest
from rich.console import Console, RenderableType

from sentinel.ui import dashboard


# ========================================
# RENDERING UTILITIES
# ========================================


def render_panel(
    console: Console,
    panel: RenderableType,
) -> str:
    """Render a Rich component and return its text content."""

    with console.capture() as capture:
        console.print(panel)

    return capture.get()


# ========================================
# SYSTEM PANEL TESTS
# ========================================


def test_system_panel(
    mock_console: Console,
    mock_system_data: None,
) -> None:
    """Verify operating system information rendering."""

    panel = dashboard.create_system_panel()

    output = render_panel(mock_console, panel)

    assert "System Information" in output
    assert "Fedora Linux 44" in output
    assert "6.12.0" in output
    assert "x86_64" in output
    assert "5d 2h 30m" in output


# ========================================
# PROCESSOR PANEL TESTS
# ========================================


def test_cpu_panel(
    mock_console: Console,
    mock_system_data: None,
) -> None:
    """Verify processor information rendering."""

    panel = dashboard.create_cpu_panel()

    output = render_panel(mock_console, panel)

    assert "Processor" in output
    assert "AMD Ryzen AI 7 350" in output
    assert "Physical Cores" in output
    assert "Logical Cores" in output
    assert "2.5 GHz" in output
    assert "5.09 GHz" in output
    assert "25.0%" in output


# ========================================
# MEMORY PANEL TESTS
# ========================================


def test_memory_panel(
    mock_console: Console,
    mock_system_data: None,
) -> None:
    """Verify RAM and swap information rendering."""

    panel = dashboard.create_memory_panel()

    output = render_panel(mock_console, panel)

    assert "Memory" in output
    assert "32.0 GiB" in output
    assert "24.0 GiB" in output
    assert "8.0 GiB" in output
    assert "2.0 GiB" in output
    assert "RAM Usage" in output
    assert "Swap Usage" in output
    assert output.count("25.0%") == 2


# ========================================
# STORAGE PANEL TESTS
# ========================================


def test_storage_panel(
    mock_console: Console,
    mock_system_data: None,
) -> None:
    """Verify disk information rendering."""

    panel = dashboard.create_storage_panel()

    output = render_panel(mock_console, panel)

    assert "Storage" in output
    assert "1000.0 GiB" in output
    assert "400.0 GiB" in output
    assert "600.0 GiB" in output
    assert "40.0%" in output


# ========================================
# BATTERY PANEL TESTS
# ========================================


def test_battery_panel(
    mock_console: Console,
    mock_system_data: None,
) -> None:
    """Verify battery information while charging."""

    panel = dashboard.create_battery_panel()

    output = render_panel(mock_console, panel)

    assert "Battery" in output
    assert "AC Power" in output
    assert "Charging" in output
    assert "Li-poly" in output
    assert "95.0%" in output
    assert "85.0%" in output
    assert "Time Remaining" not in output


def test_battery_panel_missing(
    mock_console: Console,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify rendering on systems without a battery."""

    monkeypatch.setattr(
        dashboard,
        "get_battery_info",
        lambda: None,
    )

    panel = dashboard.create_battery_panel()

    output = render_panel(mock_console, panel)

    assert "No battery detected." in output


def test_battery_panel_discharging(
    mock_console: Console,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify remaining time when running on battery power."""

    monkeypatch.setattr(
        dashboard,
        "get_battery_info",
        lambda: {
            "percent": 50.0,
            "power_plugged": False,
            "status": "Discharging",
            "time_remaining": "3h 30m",
            "health_percent": 95.0,
            "cycle_count": 100,
            "technology": "Li-poly",
        },
    )

    panel = dashboard.create_battery_panel()

    output = render_panel(mock_console, panel)

    assert "Discharging" in output
    assert "Time Remaining" in output
    assert "3h 30m" in output
    assert "50.0%" in output


# ========================================
# NETWORK PANEL TESTS
# ========================================


def test_network_panel_total_traffic(
    mock_console: Console,
    mock_system_data: None,
) -> None:
    """Verify total network traffic rendering."""

    panel = dashboard.create_network_panel()

    output = render_panel(mock_console, panel)

    assert "Total Traffic" in output
    assert "eth0" in output
    assert "192.0.2.10" in output
    assert "UP" in output
    assert "1.0 KiB" in output
    assert "2.0 KiB" in output


def test_network_panel_live_speed(
    mock_console: Console,
    mock_system_data: None,
) -> None:
    """Verify live network speed rendering."""

    speeds = {
        "eth0": {
            "upload": 1024.0,
            "download": 2048.0,
        }
    }

    panel = dashboard.create_network_panel(speeds)

    output = render_panel(mock_console, panel)

    assert "Live Speed" in output
    assert "Upload" in output
    assert "Download" in output
    assert "1.0 KiB/s" in output
    assert "2.0 KiB/s" in output


def test_network_panel_unavailable(
    mock_console: Console,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify handling of unavailable network information."""

    monkeypatch.setattr(
        dashboard,
        "get_network_info",
        lambda: None,
    )

    monkeypatch.setattr(
        dashboard,
        "get_network_traffic",
        lambda: None,
    )

    panel = dashboard.create_network_panel()

    output = render_panel(mock_console, panel)

    assert "Network information unavailable." in output


# ========================================
# RESPONSIVE DASHBOARD TESTS
# ========================================


@pytest.mark.parametrize(
    "width",
    [
        80,
        100,
        129,
        130,
        160,
        200,
    ],
)
def test_dashboard_layout(
    width: int,
    mock_system_data: None,
) -> None:
    """Verify dashboard rendering at different terminal widths."""

    console = Console(
        file=StringIO(),
        width=width,
        color_system=None,
    )

    layout = dashboard.create_dashboard(console)

    output = render_panel(console, layout)

    # Verify that all dashboard sections are present
    assert "SYSTEM OVERVIEW" in output
    assert "System Information" in output
    assert "Processor" in output
    assert "Memory" in output
    assert "Storage" in output
    assert "Battery" in output
    assert "Network" in output

    # Verify that the responsive layout switches at 130 columns
    system_line = next(
        line for line in output.splitlines() if "System Information" in line
    )

    if width >= 130:
        assert "Processor" in system_line
    else:
        assert "Processor" not in system_line
