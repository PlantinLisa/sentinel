"""Unit tests for the Sentinel dashboard."""

import pytest

from sentinel.ui.dashboard import (
    get_usage_color,
    get_battery_color,
    create_progress_bar,
    format_data_size,
    format_value,
    get_numeric_value,
)


# ========================================
# RESOURCE COLOR TESTS
# ========================================


@pytest.mark.parametrize(
    "percent, expected",
    [
        (0, "green"),
        (30, "green"),
        (59.9, "green"),
        (60, "yellow"),
        (79.9, "yellow"),
        (80, "red"),
        (100, "red"),
    ],
)
def test_usage_color(
    percent: float,
    expected: str,
) -> None:
    """Verify resource utilization color thresholds."""

    assert get_usage_color(percent) == expected


# ========================================
# BATTERY COLOR TESTS
# ========================================


@pytest.mark.parametrize(
    "percent, expected",
    [
        (0, "red"),
        (20, "red"),
        (20.1, "yellow"),
        (40, "yellow"),
        (40.1, "green"),
        (80, "green"),
        (100, "green"),
    ],
)
def test_battery_color(
    percent: float,
    expected: str,
) -> None:
    """Verify battery color thresholds."""

    assert get_battery_color(percent) == expected


# ========================================
# PROGRESS BAR TESTS
# ========================================


def test_progress_bar_empty() -> None:
    """Verify an empty progress bar."""

    result = create_progress_bar(0, width=10)

    assert result.plain.count("█") == 0
    assert result.plain.count("░") == 10


def test_progress_bar_half() -> None:
    """Verify a half-filled progress bar."""

    result = create_progress_bar(50, width=10)

    assert result.plain.count("█") == 5
    assert result.plain.count("░") == 5


def test_progress_bar_full() -> None:
    """Verify a completely filled progress bar."""

    result = create_progress_bar(100, width=10)

    assert result.plain.count("█") == 10
    assert result.plain.count("░") == 0


def test_progress_bar_negative_percent() -> None:
    """Verify that negative percentages are limited to zero."""

    result = create_progress_bar(-50, width=10)

    assert result.plain.count("█") == 0
    assert "0.0%" in result.plain


def test_progress_bar_excessive_percent() -> None:
    """Verify that percentages cannot exceed 100."""

    result = create_progress_bar(150, width=10)

    assert result.plain.count("█") == 10
    assert "100.0%" in result.plain


def test_progress_bar_unavailable() -> None:
    """Verify handling of unavailable measurements."""

    result = create_progress_bar(None)

    assert result.plain == "Unavailable"


@pytest.mark.parametrize("width", [0, -1, -10])
def test_progress_bar_invalid_width(width: int) -> None:
    """Verify that invalid progress bar widths are rejected."""

    with pytest.raises(ValueError):
        create_progress_bar(50, width=width)


def test_progress_bar_battery_mode() -> None:
    """Verify progress bar rendering in battery mode."""

    result = create_progress_bar(
        75,
        width=20,
        battery=True,
    )

    assert result.plain.count("█") == 15
    assert "75.0%" in result.plain


# ========================================
# DATA SIZE FORMATTING TESTS
# ========================================


@pytest.mark.parametrize(
    "size, expected",
    [
        (None, "N/A"),
        (-1, "N/A"),
        (0, "0.0 B"),
        (500, "500.0 B"),
        (1023, "1023.0 B"),
        (1024, "1.0 KiB"),
        (1536, "1.5 KiB"),
        (1024**2, "1.0 MiB"),
        (1024**3, "1.0 GiB"),
        (1024**4, "1.0 TiB"),
        (1024**5, "1.0 PiB"),
    ],
)
def test_format_data_size(
    size: int | float | None,
    expected: str,
) -> None:
    """Verify automatic data unit conversion."""

    assert format_data_size(size) == expected


# ========================================
# VALUE FORMATTING TESTS
# ========================================


def test_format_value_with_unit() -> None:
    """Verify formatting with a measurement unit."""

    result = format_value(16, " GiB")

    assert result.plain == "16 GiB"


def test_format_value_without_unit() -> None:
    """Verify formatting without a measurement unit."""

    result = format_value("Fedora")

    assert result.plain == "Fedora"


def test_format_value_none() -> None:
    """Verify handling of missing values."""

    result = format_value(None)

    assert result.plain == "Unavailable"


def test_format_value_zero() -> None:
    """Verify that zero is treated as a valid value."""

    result = format_value(0, "%")

    assert result.plain == "0%"


# ========================================
# NUMERIC VALUE TESTS
# ========================================


@pytest.mark.parametrize(
    "value, expected",
    [
        (100, 100.0),
        (50.5, 50.5),
        (0, 0.0),
        (-10, -10.0),
        ("100", None),
        ("invalid", None),
        (None, None),
        ([], None),
        ({}, None),
    ],
)
def test_get_numeric_value(
    value: object,
    expected: float | None,
) -> None:
    """Verify numeric type validation."""

    assert get_numeric_value(value) == expected
