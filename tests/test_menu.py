"""Automated keyboard navigation tests for Sentinel."""

from unittest.mock import patch

import pytest
from prompt_toolkit.application import create_app_session
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

from sentinel.ui.menu import MENU_OPTIONS, display_menu


# ========================================
# MENU TEST UTILITIES
# ========================================


def simulate_menu_input(keys: str) -> str:
    """Simulate keyboard input in an isolated terminal session."""

    output = DummyOutput()

    # Create a simulated keyboard input stream
    with create_pipe_input() as pipe_input:
        # Create an isolated application session
        with create_app_session(
            input=pipe_input,
            output=output,
        ):
            # Prevent output to the real terminal
            with patch(
                "sentinel.ui.menu.create_output",
                return_value=output,
            ):
                # Send simulated keyboard input
                pipe_input.send_text(keys)

                return display_menu()


# ========================================
# NUMERIC SHORTCUT TESTS
# ========================================


@pytest.mark.parametrize(
    "key, expected",
    [
        ("1", "01"),
        ("2", "02"),
        ("3", "03"),
        ("4", "04"),
        ("5", "05"),
        ("6", "06"),
        ("0", "00"),
    ],
)
def test_numeric_shortcuts(
    key: str,
    expected: str,
) -> None:
    """Verify numeric menu selection."""

    result = simulate_menu_input(key + "\r")

    assert result == expected


# ========================================
# VIM NAVIGATION TESTS
# ========================================


@pytest.mark.parametrize(
    "keys, expected",
    [
        ("j\r", "02"),
        ("jj\r", "03"),
        ("jjj\r", "04"),
        ("jjjj\r", "05"),
        ("jjjjj\r", "06"),
        ("k\r", "00"),
        ("kk\r", "06"),
        ("jk\r", "01"),
        ("kj\r", "01"),
    ],
)
def test_vim_navigation(
    keys: str,
    expected: str,
) -> None:
    """Verify navigation using Vim-style keyboard shortcuts."""

    assert simulate_menu_input(keys) == expected


# ========================================
# ARROW KEY TESTS
# ========================================


@pytest.mark.parametrize(
    "keys, expected",
    [
        ("\x1b[B\r", "02"),
        ("\x1b[A\r", "00"),
        ("\x1b[B\x1b[B\r", "03"),
        ("\x1b[B\x1b[A\r", "01"),
    ],
)
def test_arrow_navigation(
    keys: str,
    expected: str,
) -> None:
    """Verify navigation using terminal arrow key sequences."""

    assert simulate_menu_input(keys) == expected


# ========================================
# EXIT TESTS
# ========================================


def test_exit_with_q() -> None:
    """Verify that Q exits the main menu."""

    assert simulate_menu_input("q") == "00"


def test_exit_with_escape() -> None:
    """Verify that Escape exits the main menu."""

    assert simulate_menu_input("\x1b") == "00"


def test_exit_with_ctrl_c() -> None:
    """Verify that Ctrl+C exits the main menu."""

    assert simulate_menu_input("\x03") == "00"


def test_default_selection() -> None:
    """Verify that System Overview is selected by default."""

    assert simulate_menu_input("\r") == "01"


# ========================================
# INVALID INPUT TESTS
# ========================================


@pytest.mark.parametrize(
    "keys",
    [
        "9\r",
        "8\r",
        "x\r",
        "!\r",
        "z\r",
    ],
)
def test_invalid_input(keys: str) -> None:
    """Verify that unsupported keys preserve the selection."""

    assert simulate_menu_input(keys) == "01"


# ========================================
# MENU STRUCTURE TESTS
# ========================================


def test_unique_menu_identifiers() -> None:
    """Verify that all menu identifiers are unique."""

    identifiers = [number for number, _ in MENU_OPTIONS]

    assert len(identifiers) == len(set(identifiers))


def test_menu_labels_not_empty() -> None:
    """Verify that every menu option has a valid label."""

    for _, label in MENU_OPTIONS:
        assert label.strip()


def test_exit_option_exists() -> None:
    """Verify that the exit option is available."""

    assert ("00", "Exit") in MENU_OPTIONS
