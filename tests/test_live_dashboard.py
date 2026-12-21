"""Automated tests for the Sentinel live dashboard."""

from unittest.mock import MagicMock, patch

import pytest
from prompt_toolkit.application import create_app_session
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

from sentinel.ui import live_dashboard

# ========================================
# LIVE DASHBOARD TEST UTILITIES
# ========================================


def simulate_dashboard_input(keys: str) -> MagicMock:
    """Run the live dashboard using simulated keyboard input."""

    output = DummyOutput()

    # Simulate network traffic counters
    traffic = {
        "eth0": {
            "bytes_sent": 1024,
            "bytes_received": 2048,
        }
    }

    with create_pipe_input() as pipe_input:
        with create_app_session(
            input=pipe_input,
            output=output,
        ):
            with (
                patch.object(
                    live_dashboard,
                    "create_output",
                    return_value=output,
                ),
                patch.object(
                    live_dashboard,
                    "get_network_traffic",
                    return_value=traffic,
                ),
                patch.object(
                    live_dashboard.psutil,
                    "cpu_percent",
                    return_value=25.0,
                ),
                patch.object(
                    live_dashboard,
                    "create_dashboard",
                    return_value="Simulated dashboard",
                ) as mock_dashboard,
            ):
                # Send simulated keyboard input
                pipe_input.send_text(keys)

                # Start the dashboard
                live_dashboard.display_live_dashboard()

                return mock_dashboard


# ========================================
# DASHBOARD EXIT TESTS
# ========================================


@pytest.mark.parametrize(
    "key",
    [
        "q",
        "\x1b",
        "\x03",
    ],
)
def test_dashboard_exit(key: str) -> None:
    """Verify that supported exit keys close the dashboard."""

    dashboard = simulate_dashboard_input(key)

    assert dashboard.called


# ========================================
# MANUAL REFRESH TESTS
# ========================================


def test_dashboard_manual_refresh() -> None:
    """Verify that manual refresh redraws the dashboard."""

    dashboard = simulate_dashboard_input("rq")

    assert dashboard.call_count >= 2


def test_dashboard_multiple_refreshes() -> None:
    """Verify repeated manual refresh requests."""

    dashboard = simulate_dashboard_input("rrrq")

    assert dashboard.call_count >= 4


# ========================================
# PAUSE AND RESUME TESTS
# ========================================


def test_dashboard_pause() -> None:
    """Verify that pausing does not trigger an immediate refresh."""

    dashboard = simulate_dashboard_input("pq")

    dashboard.assert_called_once()


def test_dashboard_resume() -> None:
    """Verify that resuming triggers a dashboard refresh."""

    dashboard = simulate_dashboard_input("ppq")

    assert dashboard.call_count >= 2


def test_dashboard_refresh_while_paused() -> None:
    """Verify that manual refresh works while paused."""

    dashboard = simulate_dashboard_input("prq")

    assert dashboard.call_count >= 2


# ========================================
# NETWORK MODE TESTS
# ========================================


def test_default_network_mode() -> None:
    """Verify that total traffic is displayed by default."""

    dashboard = simulate_dashboard_input("q")

    assert dashboard.call_args.kwargs["speeds"] is None


def test_network_speed_mode() -> None:
    """Verify switching to live network speed mode."""

    dashboard = simulate_dashboard_input("nq")

    speeds = dashboard.call_args.kwargs["speeds"]

    assert isinstance(speeds, dict)


def test_network_mode_toggle() -> None:
    """Verify switching back to total network traffic."""

    dashboard = simulate_dashboard_input("nnq")

    assert dashboard.call_args.kwargs["speeds"] is None


def test_network_mode_multiple_toggles() -> None:
    """Verify repeated network mode switching."""

    dashboard = simulate_dashboard_input("nnnq")

    assert isinstance(
        dashboard.call_args.kwargs["speeds"],
        dict,
    )


# ========================================
# DASHBOARD NAVIGATION TESTS
# ========================================


@pytest.mark.parametrize(
    "keys",
    [
        "jq",
        "kq",
        "jjjkq",
        "\x1b[Aq",
        "\x1b[Bq",
        "\x1b[Hq",
        "\x1b[Fq",
    ],
)
def test_dashboard_navigation(keys: str) -> None:
    """Verify that navigation keys are handled without errors."""

    dashboard = simulate_dashboard_input(keys)

    assert dashboard.called


# ========================================
# COMBINED INTERACTION TESTS
# ========================================


def test_dashboard_combined_interactions() -> None:
    """Verify multiple dashboard interactions in one session."""

    dashboard = simulate_dashboard_input("jjnprpkkq")

    assert dashboard.call_count >= 4

    assert isinstance(
        dashboard.call_args.kwargs["speeds"],
        dict,
    )


def test_dashboard_invalid_keys() -> None:
    """Verify that unsupported keys do not interrupt the dashboard."""

    dashboard = simulate_dashboard_input("xyz123q")

    assert dashboard.called


# ========================================
# AUTOMATIC REFRESH TESTS
# ========================================


def test_dashboard_auto_refresh() -> None:
    """Verify that the background task refreshes the dashboard."""

    output = DummyOutput()

    with create_pipe_input() as pipe_input:
        render_count = 0

        def simulated_render(*args: object, **kwargs: object) -> str:
            """Close the dashboard after its first automatic refresh."""

            nonlocal render_count

            render_count += 1

            if render_count >= 2:
                pipe_input.send_text("q")

            return "Simulated dashboard"

        with create_app_session(
            input=pipe_input,
            output=output,
        ):
            with (
                patch.object(
                    live_dashboard,
                    "create_output",
                    return_value=output,
                ),
                patch.object(
                    live_dashboard,
                    "get_network_traffic",
                    return_value=None,
                ),
                patch.object(
                    live_dashboard.psutil,
                    "cpu_percent",
                    return_value=25.0,
                ),
                patch.object(
                    live_dashboard,
                    "create_dashboard",
                    side_effect=simulated_render,
                ),
            ):
                live_dashboard.display_live_dashboard()

    assert render_count >= 2
