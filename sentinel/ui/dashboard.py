"""Visual system monitoring dashboard for Sentinel."""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.console import Group

from sentinel.modules.system_overview import (
    get_system_info,
    get_cpu_info,
    get_memory_info,
    get_swap_info,
    get_disk_info,
    get_battery_info,
    get_network_info,
    get_network_traffic,
)


# ========================================
# DASHBOARD CONSTANTS
# ========================================

BORDER_COLOR = "cyan"
TITLE_COLOR = "bold cyan"
LABEL_COLOR = "bold white"
VALUE_COLOR = "white"

LOW_USAGE_COLOR = "green"
MEDIUM_USAGE_COLOR = "yellow"
HIGH_USAGE_COLOR = "red"


# ========================================
# COLOR MANAGEMENT
# ========================================


def get_usage_color(percent: float) -> str:
    """Return a color based on resource utilization."""

    if percent >= 80:
        return HIGH_USAGE_COLOR

    if percent >= 60:
        return MEDIUM_USAGE_COLOR

    return LOW_USAGE_COLOR


def get_battery_color(percent: float) -> str:
    """Return a color based on remaining battery capacity."""

    if percent <= 20:
        return "red"

    if percent <= 40:
        return "yellow"

    return "green"


# ========================================
# PROGRESS BARS
# ========================================


def create_progress_bar(
    percent: float | None,
    width: int = 25,
    battery: bool = False,
) -> Text:
    """Create a color-coded progress bar."""

    # Handle unavailable measurements
    if percent is None:
        return Text("Unavailable", style="dim")

    # Prevent invalid progress bar dimensions
    if width <= 0:
        raise ValueError("Width must be greater than zero.")

    # Keep the percentage within valid boundaries
    percent = max(0.0, min(percent, 100.0))

    # Calculate filled and remaining segments
    filled = round((percent / 100) * width)
    remaining = width - filled

    # Select the appropriate color scheme
    if battery:
        color = get_battery_color(percent)
    else:
        color = get_usage_color(percent)

    # Build the visual progress bar
    bar = Text()

    bar.append("█" * filled, style=color)
    bar.append("░" * remaining, style="dim white")
    bar.append(f"  {percent:5.1f}%", style=color)

    return bar


# ========================================
# TABLE MANAGEMENT
# ========================================


def create_info_table() -> Table:
    """Create a reusable two-column information table."""

    table = Table.grid(
        expand=True,
        padding=(0, 2),
    )

    # Add label and value columns
    table.add_column(
        style=LABEL_COLOR,
        no_wrap=True,
    )

    table.add_column(
        style=VALUE_COLOR,
        ratio=1,
    )

    return table


# ========================================
# SYSTEM INFORMATION PANEL
# ========================================


def create_system_panel() -> Panel:
    """Create a panel containing operating system information."""

    # Collect system information
    system = get_system_info()

    # Create the information table
    table = create_info_table()

    # Populate the table
    table.add_row("Operating System", Text(system["os"]))
    table.add_row("Kernel", Text(system["kernel"]))
    table.add_row("Architecture", Text(system["architecture"]))
    table.add_row("Uptime", Text(system["uptime"]))

    # Return the completed panel
    return Panel(
        table,
        title="System Information",
        title_align="left",
        border_style=BORDER_COLOR,
        padding=(1, 2),
    )


# ========================================
# VALUE FORMATTING
# ========================================


def format_value(
    value: object,
    unit: str = "",
) -> Text:
    """Format a value with an optional unit."""

    if value is None:
        return Text("Unavailable", style="dim")

    return Text(f"{value}{unit}")


def get_numeric_value(value: object) -> float | None:
    """Return a numeric value if available."""

    if isinstance(value, (int, float)):
        return float(value)

    return None


# ========================================
# PROCESSOR PANEL
# ========================================


def create_cpu_panel() -> Panel:
    """Create a panel containing processor information."""

    # Collect CPU information
    cpu = get_cpu_info()

    table = create_info_table()

    # Display processor specifications
    table.add_row(
        "Model",
        format_value(cpu["model"]),
    )

    table.add_row(
        "Physical Cores",
        format_value(cpu["physical_cores"]),
    )

    table.add_row(
        "Logical Cores",
        format_value(cpu["logical_cores"]),
    )

    table.add_row(
        "Frequency",
        format_value(cpu["current_frequency_ghz"], " GHz"),
    )

    table.add_row(
        "Max Frequency",
        format_value(cpu["max_frequency_ghz"], " GHz"),
    )

    # Display CPU utilization
    table.add_row(
        "CPU Usage",
        create_progress_bar(get_numeric_value(cpu["usage_percent"])),
    )

    return Panel(
        table,
        title="Processor",
        title_align="left",
        border_style=BORDER_COLOR,
        padding=(0, 2),
    )


# ========================================
# MEMORY PANEL
# ========================================


def create_memory_panel() -> Panel:
    """Create a panel containing RAM and swap usage."""

    # Collect memory statistics
    memory = get_memory_info()
    swap = get_swap_info()

    table = create_info_table()

    # Physical memory
    table.add_row(
        "Total RAM",
        format_value(memory["total_gib"], " GiB"),
    )

    table.add_row(
        "Used RAM",
        format_value(memory["used_gib"], " GiB"),
    )

    table.add_row(
        "Available RAM",
        format_value(memory["available_gib"], " GiB"),
    )

    table.add_row(
        "RAM Usage",
        create_progress_bar(memory["usage_percent"]),
    )

    # Separate RAM and swap statistics
    table.add_row("", "")

    # Swap memory
    table.add_row(
        "Total Swap",
        format_value(swap["total_gib"], " GiB"),
    )

    table.add_row(
        "Used Swap",
        format_value(swap["used_gib"], " GiB"),
    )

    table.add_row(
        "Swap Usage",
        create_progress_bar(swap["usage_percent"]),
    )

    return Panel(
        table,
        title="Memory",
        title_align="left",
        border_style=BORDER_COLOR,
        padding=(0, 2),
    )


# ========================================
# STORAGE PANEL
# ========================================


def create_storage_panel() -> Panel:
    """Create a panel containing root filesystem usage."""

    # Collect disk information
    disk = get_disk_info()

    table = create_info_table()

    table.add_row(
        "Mount Point",
        Text("/"),
    )

    table.add_row(
        "Total Space",
        format_value(disk["total_gib"], " GiB"),
    )

    table.add_row(
        "Used Space",
        format_value(disk["used_gib"], " GiB"),
    )

    table.add_row(
        "Free Space",
        format_value(disk["free_gib"], " GiB"),
    )

    table.add_row(
        "Disk Usage",
        create_progress_bar(disk["usage_percent"]),
    )

    return Panel(
        table,
        title="Storage",
        title_align="left",
        border_style=BORDER_COLOR,
        padding=(0, 2),
    )


# ========================================
# BATTERY PANEL
# ========================================


def create_battery_panel() -> Panel:
    """Create a panel containing battery information."""

    # Collect battery information
    battery = get_battery_info()

    # Handle devices without a detectable battery
    if battery is None:
        return Panel(
            Text("No battery detected.", style="dim"),
            title="Battery",
            title_align="left",
            border_style=BORDER_COLOR,
            padding=(0, 2),
        )

    table = create_info_table()

    # Determine the current power source
    plugged = battery["power_plugged"]

    if plugged is True:
        power_source = Text("AC Power", style="green")
    elif plugged is False:
        power_source = Text("Battery", style="yellow")
    else:
        power_source = Text("Unknown", style="dim")

    table.add_row(
        "Power Source",
        power_source,
    )

    table.add_row(
        "Status",
        format_value(battery["status"]),
    )

    table.add_row(
        "Technology",
        format_value(battery["technology"]),
    )

    table.add_row(
        "Cycle Count",
        format_value(battery["cycle_count"]),
    )

    table.add_row(
        "Battery Health",
        format_value(battery["health_percent"], "%"),
    )

    # Display remaining time when running on battery
    if plugged is False:
        table.add_row(
            "Time Remaining",
            format_value(battery["time_remaining"]),
        )

    # Display battery level with reversed color logic
    table.add_row(
        "Battery Level",
        create_progress_bar(
            get_numeric_value(battery["percent"]),
            battery=True,
        ),
    )

    return Panel(
        table,
        title="Battery",
        title_align="left",
        border_style=BORDER_COLOR,
        padding=(0, 2),
    )


# ========================================
# NETWORK DATA FORMATTING
# ========================================


def format_data_size(size: int | float | None) -> str:
    """Convert bytes into a human-readable data size."""

    if size is None or size < 0:
        return "N/A"

    units = ("B", "KiB", "MiB", "GiB", "TiB", "PiB")

    value = float(size)

    # Select the most appropriate unit
    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.1f} {unit}"

        value /= 1024

    return "N/A"


# ========================================
# NETWORK PANEL
# ========================================


def create_network_panel(
    speeds: dict[str, dict[str, float]] | None = None,
) -> Panel:
    """Display network traffic totals or live transfer speeds."""

    # Collect network information
    interfaces = get_network_info()

    # Determine the active display mode
    speed_mode = speeds is not None

    # Only collect traffic totals when required
    traffic = None if speed_mode else get_network_traffic()

    title = "Network — Live Speed" if speed_mode else "Network — Total Traffic"

    # Handle unavailable network information
    if interfaces is None:
        return Panel(
            Text("Network information unavailable.", style="dim"),
            title=title,
            title_align="left",
            border_style=BORDER_COLOR,
            padding=(0, 1),
        )

    # Create the network table
    table = Table(
        expand=True,
        box=None,
        padding=(0, 1),
        header_style="bold cyan",
    )

    table.add_column("Interface", style="bold white")
    table.add_column("Status")
    table.add_column("IPv4")

    # Adjust column headers based on display mode
    if speed_mode:
        table.add_column("↑ Upload", justify="right")
        table.add_column("↓ Download", justify="right")
    else:
        table.add_column("Sent", justify="right")
        table.add_column("Received", justify="right")

    for name, info in interfaces.items():
        # Determine interface status
        if info["is_up"] is True:
            status = Text("UP", style="green")

        elif info["is_up"] is False:
            status = Text("DOWN", style="red")

        else:
            status = Text("N/A", style="dim")

        # Extract the first IPv4 address
        ipv4 = info.get("ipv4")
        ip_address = "N/A"

        if isinstance(ipv4, list) and ipv4:
            first_address = ipv4[0]

            if isinstance(first_address, dict):
                ip_address = str(first_address.get("address") or "N/A")

        # Display live network speeds
        if speeds is not None:
            speed = speeds.get(name)

            if speed is not None:
                upload = format_data_size(speed["upload"])
                download = format_data_size(speed["download"])

                sent = Text(
                    f"{upload}/s",
                    style="yellow",
                )

                received = Text(
                    f"{download}/s",
                    style="green",
                )

            else:
                sent = Text("N/A", style="dim")
                received = Text("N/A", style="dim")

        # Display cumulative traffic statistics
        else:
            interface_traffic = traffic.get(name, {}) if traffic is not None else {}

            sent = Text(format_data_size(interface_traffic.get("bytes_sent")))

            received = Text(format_data_size(interface_traffic.get("bytes_received")))

        # Add interface information to the table
        table.add_row(
            Text(name),
            status,
            Text(ip_address),
            sent,
            received,
        )

    return Panel(
        table,
        title=title,
        title_align="left",
        border_style=BORDER_COLOR,
        padding=(0, 1),
    )


# ========================================
# DASHBOARD LAYOUT
# ========================================


def create_dashboard(
    console: Console,
    speeds: dict[str, dict[str, float]] | None = None,
) -> Group:
    """Build a responsive system overview dashboard."""

    # Create the dashboard title
    title = Text(
        "SENTINEL — SYSTEM OVERVIEW",
        style="bold cyan",
        justify="center",
    )

    # Create dashboard panels
    system_panel = create_system_panel()
    cpu_panel = create_cpu_panel()
    memory_panel = create_memory_panel()
    storage_panel = create_storage_panel()
    battery_panel = create_battery_panel()
    network_panel = create_network_panel(speeds)

    # Use two columns on wider terminals
    if console.width >= 130:
        grid = Table.grid(
            expand=True,
            padding=(0, 1),
        )

        # Create two equally sized columns
        grid.add_column(ratio=1)
        grid.add_column(ratio=1)

        # Match panel heights within each row
        system_panel.height = 8
        cpu_panel.height = 8

        memory_panel.height = 10
        storage_panel.height = 10

        # Add panels to the dashboard
        grid.add_row(system_panel, cpu_panel)
        grid.add_row(memory_panel, storage_panel)
        grid.add_row(battery_panel, network_panel)

        return Group(
            title,
            Text(""),
            grid,
        )

    # Use a single column on smaller terminals
    return Group(
        title,
        Text(""),
        system_panel,
        cpu_panel,
        memory_panel,
        storage_panel,
        battery_panel,
        network_panel,
    )
