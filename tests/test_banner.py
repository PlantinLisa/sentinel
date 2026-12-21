"""Unit tests for the responsive Sentinel banner."""

from io import StringIO

import pytest

from rich.console import Console

from sentinel import __version__
from sentinel.ui.banner import (
    BANNER,
    BANNER_WIDTH,
    COMPACT_BANNER,
    display_banner,
)


# ========================================
# TEST UTILITIES
# ========================================


def render_banner(width: int) -> str:
    """Render the banner using a simulated terminal width."""

    buffer = StringIO()

    console = Console(
        file=buffer,
        width=width,
        color_system=None,
    )

    display_banner(console)

    return buffer.getvalue()


# ========================================
# BANNER TESTS
# ========================================


def test_banner_large_terminal() -> None:
    """Verify that wide terminals display the full banner."""

    output = render_banner(120)

    for line in BANNER.splitlines():
        assert line in output


def test_banner_compact_terminal() -> None:
    """Verify that medium terminals display the compact banner."""

    output = render_banner(50)

    assert COMPACT_BANNER in output
    assert "█" not in output


def test_banner_small_terminal() -> None:
    """Verify fallback text on very narrow terminals."""

    output = render_banner(12)

    assert "SENTINEL" in output
    assert "█" not in output


def test_banner_version() -> None:
    """Verify that the application version is displayed."""

    output = render_banner(100)

    assert f"v{__version__}" in output


def test_banner_subtitle() -> None:
    """Verify that the application subtitle is displayed."""

    output = render_banner(100)

    assert "Linux Security Toolkit" in output


@pytest.mark.parametrize(
    "width, full_banner",
    [
        (BANNER_WIDTH + 3, False),
        (BANNER_WIDTH + 4, True),
        (BANNER_WIDTH + 5, True),
    ],
)
def test_banner_width_boundary(
    width: int,
    full_banner: bool,
) -> None:
    """Verify the exact full-banner width threshold."""

    output = render_banner(width)

    assert ("█" in output) == full_banner


def test_banner_compact_boundary() -> None:
    """Verify the minimum width of the compact banner."""

    output = render_banner(len(COMPACT_BANNER))

    assert COMPACT_BANNER in output
