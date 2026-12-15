"""Banner and branding for the Sentinel terminal interface."""

from rich.align import Align
from rich.console import Console
from rich.text import Text

from sentinel import __version__


# ========================================
# BANNER CONSTANTS
# ========================================

BANNER = """\
███████╗███████╗███╗   ██╗████████╗██╗███╗   ██╗███████╗██╗
██╔════╝██╔════╝████╗  ██║╚══██╔══╝██║████╗  ██║██╔════╝██║
███████╗█████╗  ██╔██╗ ██║   ██║   ██║██╔██╗ ██║█████╗  ██║
╚════██║██╔══╝  ██║╚██╗██║   ██║   ██║██║╚██╗██║██╔══╝  ██║
███████║███████╗██║ ╚████║   ██║   ██║██║ ╚████║███████╗███████╗
╚══════╝╚══════╝╚═╝  ╚═══╝   ╚═╝   ╚═╝╚═╝  ╚═══╝╚══════╝╚══════╝"""

COMPACT_BANNER = "S E N T I N E L"

BANNER_WIDTH = max(len(line) for line in BANNER.splitlines())


# ========================================
# DISPLAY BANNER
# ========================================


def display_banner(console: Console) -> None:
    """Display the Sentinel banner based on terminal width."""

    # Select a banner that fits the current terminal width
    if console.width >= BANNER_WIDTH + 4:
        banner = BANNER
    elif console.width >= len(COMPACT_BANNER):
        banner = COMPACT_BANNER
    else:
        banner = "SENTINEL"

    # Create the styled application logo
    logo = Text(banner, style="bold cyan")

    # Create the application subtitle
    subtitle = Text()
    subtitle.append("Linux Security Toolkit", style="white")
    subtitle.append("  |  ", style="dim")
    subtitle.append(f"v{__version__}", style="bold cyan")

    # Center the entire logo as a single block
    console.print()
    console.print(Align.center(logo))
    console.print(Align.center(subtitle))
    console.print()
