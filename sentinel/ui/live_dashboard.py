"""Interactive real-time system dashboard for Sentinel."""

import asyncio
import time
from datetime import datetime
from io import StringIO

import psutil

from prompt_toolkit import Application
from prompt_toolkit.data_structures import Point
from prompt_toolkit.formatted_text import ANSI, FormattedText
from prompt_toolkit.formatted_text import to_formatted_text
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.key_binding.key_processor import KeyPressEvent
from prompt_toolkit.layout import Layout, Window, HSplit
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.output import create_output

from rich.console import Console

from sentinel.ui.dashboard import create_dashboard

from sentinel.modules.system_overview import (
    get_network_traffic,
    calculate_network_speed,
)


# ========================================
# LIVE DASHBOARD
# ========================================


def display_live_dashboard() -> None:
    """Display the interactive real-time system dashboard."""

    # Initialize application state
    paused = False
    scroll_position = 0
    line_count = 1

    # Initialize network monitoring state
    show_network_speed = False

    previous_traffic = get_network_traffic()
    previous_time = time.monotonic()

    network_speeds: dict[str, dict[str, float]] = {}

    last_update = "Loading..."
    dashboard_content = FormattedText([("ansicyan", "Loading system information...")])

    # Initialize terminal output and keyboard bindings
    output = create_output()
    bindings = KeyBindings()

    # Initialize CPU utilization measurements
    psutil.cpu_percent(interval=None)

    # ========================================
    # DASHBOARD RENDERING
    # ========================================

    def refresh_dashboard() -> None:
        """Collect system data and render the dashboard."""

        nonlocal dashboard_content
        nonlocal last_update
        nonlocal line_count
        nonlocal scroll_position
        nonlocal previous_traffic
        nonlocal previous_time
        nonlocal network_speeds

        # Collect current network traffic
        current_traffic = get_network_traffic()
        current_time = time.monotonic()

        # Calculate the actual measurement interval
        elapsed = current_time - previous_time

        # Calculate network transfer speeds
        if (
            previous_traffic is not None
            and current_traffic is not None
            and elapsed >= 0.1
        ):
            network_speeds = calculate_network_speed(
                previous_traffic,
                current_traffic,
                elapsed,
            )

        else:
            network_speeds = {}

        # Store measurements for the next refresh
        previous_traffic = current_traffic
        previous_time = current_time

        # Retrieve the current terminal dimensions
        terminal_width = output.get_size().columns

        # Create an in-memory text buffer
        buffer = StringIO()

        # Render Rich content without writing directly to stdout
        console = Console(
            file=buffer,
            width=max(terminal_width, 1),
            force_terminal=True,
            color_system="standard",
        )

        # Render the selected network display mode
        console.print(
            create_dashboard(
                console,
                speeds=(network_speeds if show_network_speed else None),
            )
        )

        # Convert Rich ANSI output to prompt_toolkit text
        rendered = buffer.getvalue().rstrip("\n")

        dashboard_content = FormattedText(to_formatted_text(ANSI(rendered)))

        # Update dashboard state
        line_count = max(1, len(rendered.splitlines()))

        scroll_position = min(
            scroll_position,
            line_count - 1,
        )

        last_update = datetime.now().strftime("%H:%M:%S")

    def get_dashboard_content() -> FormattedText:
        """Return the latest rendered dashboard."""

        return dashboard_content

    def get_cursor_position() -> Point:
        """Return the current vertical navigation position."""

        return Point(x=0, y=scroll_position)

    def get_footer() -> FormattedText:
        """Display dashboard status and keyboard shortcuts."""

        status = "PAUSED" if paused else "LIVE"
        color = "ansiyellow" if paused else "ansigreen"

        return FormattedText(
            [
                (f"bold {color}", f"  ● {status}"),
                ("ansibrightblack", f"  |  {last_update}"),
                ("ansicyan", "  |  ↑ ↓ "),
                ("ansiwhite", "Scroll"),
                ("ansicyan", "  P "),
                ("ansiwhite", "Pause/Resume"),
                ("ansicyan", "  R "),
                ("ansiwhite", "Refresh"),
                ("ansicyan", "  N "),
                ("ansiwhite", "Network"),
                ("ansicyan", "  Esc / Q "),
                ("ansiwhite", "Back"),
            ]
        )

    # ========================================
    # KEYBOARD NAVIGATION
    # ========================================

    @bindings.add("escape")
    @bindings.add("q")
    @bindings.add("c-c")
    def exit_dashboard(event: KeyPressEvent) -> None:
        """Return to the main menu."""

        event.app.exit()

    @bindings.add("n")
    def toggle_network_mode(event: KeyPressEvent) -> None:
        """Switch between traffic totals and live network speeds."""

        nonlocal show_network_speed

        # Toggle the network display mode
        show_network_speed = not show_network_speed

        # Refresh the dashboard immediately
        refresh_dashboard()
        event.app.invalidate()

    @bindings.add("p")
    def toggle_pause(event: KeyPressEvent) -> None:
        """Pause or resume automatic updates."""

        nonlocal paused

        paused = not paused

        if not paused:
            refresh_dashboard()

        event.app.invalidate()

    @bindings.add("r")
    def manual_refresh(event: KeyPressEvent) -> None:
        """Refresh dashboard data manually."""

        refresh_dashboard()
        event.app.invalidate()

    @bindings.add("up")
    @bindings.add("k")
    def scroll_up(event: KeyPressEvent) -> None:
        """Move upwards through the dashboard."""

        nonlocal scroll_position

        scroll_position = max(0, scroll_position - 1)

    @bindings.add("down")
    @bindings.add("j")
    def scroll_down(event: KeyPressEvent) -> None:
        """Move downwards through the dashboard."""

        nonlocal scroll_position

        scroll_position = min(
            line_count - 1,
            scroll_position + 1,
        )

    @bindings.add("home")
    def scroll_top(event: KeyPressEvent) -> None:
        """Move to the top of the dashboard."""

        nonlocal scroll_position

        scroll_position = 0

    @bindings.add("end")
    def scroll_bottom(event: KeyPressEvent) -> None:
        """Move to the bottom of the dashboard."""

        nonlocal scroll_position

        scroll_position = line_count - 1

    # ========================================
    # AUTOMATIC UPDATES
    # ========================================

    async def auto_refresh() -> None:
        """Refresh system information once per second."""

        while True:
            # Allow the application to remain responsive
            await asyncio.sleep(1)

            if not paused:
                refresh_dashboard()
                application.invalidate()

    # ========================================
    # APPLICATION INITIALIZATION
    # ========================================

    # Create the dashboard content
    dashboard_control = FormattedTextControl(
        text=get_dashboard_content,
        focusable=True,
        show_cursor=False,
        get_cursor_position=get_cursor_position,
    )

    # Create the scrollable dashboard window
    dashboard_window = Window(
        content=dashboard_control,
        always_hide_cursor=True,
        wrap_lines=False,
    )

    # Create the keyboard shortcut footer
    footer_window = Window(
        content=FormattedTextControl(
            text=get_footer,
        ),
        height=1,
        always_hide_cursor=True,
        wrap_lines=False,
    )

    # Stack the dashboard and footer vertically
    layout = Layout(
        HSplit(
            [
                dashboard_window,
                footer_window,
            ]
        ),
        focused_element=dashboard_window,
    )

    # Initialize the interactive application
    application: Application[None] = Application(
        layout=layout,
        key_bindings=bindings,
        full_screen=True,
        mouse_support=False,
        output=output,
    )

    def start_updates() -> None:
        """Start the background refresh task."""

        application.create_background_task(auto_refresh())

    # Render the initial dashboard
    refresh_dashboard()

    # Start the application
    application.run(pre_run=start_updates)
