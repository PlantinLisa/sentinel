"""Main entry point for Sentinel."""

from rich.console import Console
from rich.align import Align
from rich.panel import Panel

from sentinel.ui.banner import display_banner
from sentinel.ui.menu import display_menu, MENU_OPTIONS
from sentinel.ui.live_dashboard import display_live_dashboard


# ========================================
# PLACEHOLDER SCREEN
# ========================================


def display_placeholder(
    console: Console,
    option_name: str,
) -> None:
    """Display a temporary screen for unfinished modules."""

    console.clear()

    display_banner(console)

    panel = Panel(
        "[yellow]This module is under development.[/yellow]",
        title=f"[bold cyan]{option_name}[/bold cyan]",
        border_style="cyan",
        padding=(1, 4),
        expand=False,
    )

    console.print(Align.center(panel))
    console.print()

    console.input("[dim]Press Enter to return to the main menu...[/dim]")


# ========================================
# MAIN APPLICATION
# ========================================


def main() -> None:
    """Initialize and run the Sentinel application."""

    # Initialize the Rich console
    console = Console()

    # Create a lookup dictionary for menu options
    menu_options = dict(MENU_OPTIONS)

    try:
        # Keep the application running until the user exits
        while True:
            console.clear()

            display_banner(console)

            # Wait for the user to select an option
            choice = display_menu()

            # Exit the application
            if choice == "00":
                break

            # Open the system monitoring dashboard
            elif choice == "01":
                display_live_dashboard()

            # Display placeholders for unfinished modules
            elif choice in menu_options:
                display_placeholder(
                    console,
                    menu_options[choice],
                )

    except (KeyboardInterrupt, EOFError):
        pass

    finally:
        # Clean up the terminal before exiting
        console.clear()

        console.print("[bold cyan]Sentinel[/bold cyan] [dim]closed.[/dim]")


# ========================================
# PROGRAM ENTRY POINT
# ========================================

if __name__ == "__main__":
    main()
