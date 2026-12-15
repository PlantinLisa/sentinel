"""Main entry point for Sentinel."""

from rich.console import Console

from sentinel.ui.banner import display_banner


# ========================================
# MAIN APPLICATION
# ========================================


def main() -> None:
    """Initialize and run the Sentinel application."""

    # Initialize the Rich console
    console = Console()

    # Clear the terminal screen
    console.clear()

    # Display the application banner
    display_banner(console)


# ========================================
# PROGRAM ENTRY POINT
# ========================================

if __name__ == "__main__":
    main()
