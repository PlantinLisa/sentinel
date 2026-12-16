"""System information collection for Sentinel."""

import platform
import socket
import time
from pathlib import Path

import psutil


# ========================================
# SYSTEM INFORMATION
# ========================================


def get_os_name() -> str:
    """Return the Linux distribution name and version."""

    try:
        # Read the operating system identification
        os_info = platform.freedesktop_os_release()

        return os_info.get("PRETTY_NAME", "Unknown Linux Distribution")

    except OSError:
        return platform.system() or "Unknown"


def get_uptime() -> str:
    """Return the system uptime in a human-readable format."""

    # Calculate seconds since the last system boot
    uptime_seconds = max(0, int(time.time() - psutil.boot_time()))

    # Convert seconds into days, hours and minutes
    days, remainder = divmod(uptime_seconds, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, _ = divmod(remainder, 60)

    return f"{days}d {hours}h {minutes}m"


def get_system_info() -> dict[str, str]:
    """Collect general operating system information."""

    return {
        "os": get_os_name(),
        "kernel": platform.release() or "Unknown",
        "architecture": platform.machine() or "Unknown",
        "uptime": get_uptime(),
    }


# ========================================
# CPU INFORMATION
# ========================================


def get_cpu_model() -> str:
    """Return the CPU model name from /proc/cpuinfo."""

    cpu_info_path = Path("/proc/cpuinfo")

    try:
        # Read CPU information from the Linux virtual filesystem
        with cpu_info_path.open("r", encoding="utf-8") as file:
            for line in file:
                # Extract the first available CPU model name
                key, _, value = line.partition(":")

                if key.strip() == "model name":
                    return value.strip() or "Unknown"

    except OSError:
        return "Unknown"

    return platform.processor() or "Unknown"


def get_cpu_frequency() -> dict[str, float | None]:
    """Return average current and highest maximum frequency in GHz."""

    try:
        # Retrieve frequency information for each logical CPU
        frequencies = psutil.cpu_freq(percpu=True)

        if frequencies:
            # Calculate the average current frequency
            current = sum(cpu.current for cpu in frequencies) / len(frequencies)

            # Find the highest reported maximum frequency
            maximum = max(cpu.max for cpu in frequencies)

            return {
                "current": round(current / 1000, 2),
                "maximum": (round(maximum / 1000, 2) if maximum > 0 else None),
            }

    except (OSError, NotImplementedError):
        pass

    return {
        "current": None,
        "maximum": None,
    }


def get_cpu_info() -> dict[str, object]:
    """Collect CPU hardware and utilization information."""

    # Retrieve frequency information
    frequency = get_cpu_frequency()

    # Collect CPU utilization since the previous measurement
    cpu_usage = psutil.cpu_percent(interval=None)

    per_cpu_usage = psutil.cpu_percent(
        interval=None,
        percpu=True,
    )

    return {
        "model": get_cpu_model(),
        "physical_cores": psutil.cpu_count(logical=False),
        "logical_cores": psutil.cpu_count(logical=True),
        "current_frequency_ghz": frequency["current"],
        "max_frequency_ghz": frequency["maximum"],
        "usage_percent": cpu_usage,
        "per_cpu_usage": per_cpu_usage,
    }


# ========================================
# MEMORY INFORMATION
# ========================================


def bytes_to_gib(value: int) -> float:
    """Convert bytes to gibibytes."""

    return round(value / (1024**3), 2)


def get_memory_info() -> dict[str, int | float]:
    """Collect physical memory information."""

    # Retrieve virtual memory statistics
    memory = psutil.virtual_memory()

    return {
        "total_gib": bytes_to_gib(memory.total),
        "used_gib": bytes_to_gib(memory.total - memory.available),
        "available_gib": bytes_to_gib(memory.available),
        "free_gib": bytes_to_gib(memory.free),
        "usage_percent": memory.percent,
    }


def get_swap_info() -> dict[str, int | float]:
    """Collect swap memory information."""

    # Retrieve swap memory statistics
    swap = psutil.swap_memory()

    return {
        "total_gib": bytes_to_gib(swap.total),
        "used_gib": bytes_to_gib(swap.used),
        "free_gib": bytes_to_gib(swap.free),
        "usage_percent": swap.percent,
    }


# ========================================
# DISK INFORMATION
# ========================================


def get_disk_info() -> dict[str, float | None]:
    """Collect disk usage information for the root filesystem."""

    try:
        # Retrieve root filesystem usage
        disk = psutil.disk_usage("/")

        return {
            "total_gib": bytes_to_gib(disk.total),
            "used_gib": bytes_to_gib(disk.used),
            "free_gib": bytes_to_gib(disk.free),
            "usage_percent": disk.percent,
        }

    except OSError:
        # Return unavailable values if disk access fails
        return {
            "total_gib": None,
            "used_gib": None,
            "free_gib": None,
            "usage_percent": None,
        }


# ========================================
# BATTERY INFORMATION
# ========================================


def read_system_file(path: Path) -> str | None:
    """Safely read a value from a Linux system file."""

    try:
        # Read the file and remove surrounding whitespace
        return path.read_text(encoding="utf-8").strip() or None

    except (OSError, UnicodeError):
        return None


def read_system_int(path: Path) -> int | None:
    """Safely read an integer from a Linux system file."""

    value = read_system_file(path)

    if value is None:
        return None

    try:
        return int(value)

    except ValueError:
        return None


def get_battery_path() -> Path | None:
    """Locate the first available internal battery."""

    power_supply = Path("/sys/class/power_supply")

    try:
        # Search for system batteries such as BAT0 and BAT1
        for battery in sorted(power_supply.glob("BAT*")):
            battery_type = read_system_file(battery / "type")
            present = read_system_file(battery / "present")

            if battery_type == "Battery" and present != "0":
                return battery

    except OSError:
        return None

    return None


def get_battery_health(battery_path: Path) -> float | None:
    """Calculate battery health using reported capacity values."""

    # Support both energy-based and charge-based batteries
    capacity_types = (
        ("energy_full", "energy_full_design"),
        ("charge_full", "charge_full_design"),
    )

    for full_file, design_file in capacity_types:
        # Read current and original full charge capacities
        full = read_system_int(battery_path / full_file)
        design = read_system_int(battery_path / design_file)

        # Validate values and prevent division by zero
        if full is not None and design is not None and full > 0 and design > 0:
            return round((full / design) * 100, 2)

    return None


def format_battery_time(seconds: int) -> str | None:
    """Convert remaining battery seconds into hours and minutes."""

    # Ignore unknown or unlimited battery time
    if seconds < 0:
        return None

    # Convert seconds into hours and minutes
    hours, remainder = divmod(seconds, 3600)
    minutes, _ = divmod(remainder, 60)

    return f"{hours}h {minutes}m"


def get_battery_info() -> dict[str, object] | None:
    """Collect battery status, health and hardware information."""

    try:
        battery = psutil.sensors_battery()

    except (OSError, NotImplementedError, AttributeError):
        battery = None

    # Locate the internal battery in sysfs
    battery_path = get_battery_path()

    # Handle systems without a detectable battery
    if battery is None and battery_path is None:
        return None

    # Initialize optional battery information
    health = None
    cycles = None
    status = None
    technology = None
    capacity = None

    if battery_path is not None:
        # Retrieve additional hardware information
        health = get_battery_health(battery_path)

        cycles = read_system_int(battery_path / "cycle_count")

        status = read_system_file(battery_path / "status")

        technology = read_system_file(battery_path / "technology")

        capacity = read_system_int(battery_path / "capacity")

    # Return combined battery information
    return {
        "percent": (battery.percent if battery is not None else capacity),
        "power_plugged": (battery.power_plugged if battery is not None else None),
        "status": status,
        "time_remaining": (
            format_battery_time(battery.secsleft) if battery is not None else None
        ),
        "health_percent": health,
        "cycle_count": cycles,
        "technology": technology,
    }


# ========================================
# NETWORK INFORMATION
# ========================================


def get_network_info() -> dict[str, dict[str, object]] | None:
    """Collect information about local network interfaces."""

    try:
        # Retrieve network addresses and interface statistics
        addresses = psutil.net_if_addrs()
        statistics = psutil.net_if_stats()

    except (OSError, NotImplementedError):
        return None

    # Store information for each network interface
    interfaces: dict[str, dict[str, object]] = {}

    for name, interface_addresses in addresses.items():
        # Retrieve statistics for the current interface
        stats = statistics.get(name)

        # Initialize address containers
        ipv4_addresses: list[dict[str, str | None]] = []
        ipv6_addresses: list[dict[str, str | None]] = []
        mac_address: str | None = None

        # Identify address types
        for address in interface_addresses:
            if address.family == socket.AF_INET:
                ipv4_addresses.append(
                    {
                        "address": address.address,
                        "netmask": address.netmask,
                    }
                )

            elif address.family == socket.AF_INET6:
                ipv6_addresses.append(
                    {
                        "address": address.address,
                        "netmask": address.netmask,
                    }
                )

            elif address.family == psutil.AF_LINK:
                mac_address = address.address

        # Store collected interface information
        interfaces[name] = {
            "is_up": stats.isup if stats else None,
            "ipv4": ipv4_addresses,
            "ipv6": ipv6_addresses,
            "mac_address": mac_address,
            "speed_mbps": (stats.speed if stats and stats.speed > 0 else None),
            "mtu": stats.mtu if stats else None,
        }

    return interfaces


def get_network_traffic() -> dict[str, dict[str, int]] | None:
    """Collect network traffic counters for each interface."""

    try:
        # Retrieve traffic statistics per network interface
        counters = psutil.net_io_counters(pernic=True)

    except (OSError, NotImplementedError):
        return None

    traffic: dict[str, dict[str, int]] = {}

    for name, stats in counters.items():
        traffic[name] = {
            "bytes_sent": stats.bytes_sent,
            "bytes_received": stats.bytes_recv,
            "packets_sent": stats.packets_sent,
            "packets_received": stats.packets_recv,
            "errors_in": stats.errin,
            "errors_out": stats.errout,
            "dropped_in": stats.dropin,
            "dropped_out": stats.dropout,
        }

    return traffic


# ========================================
# NETWORK SPEED CALCULATION
# ========================================


def calculate_network_speed(
    previous: dict[str, dict[str, int]],
    current: dict[str, dict[str, int]],
    elapsed: float,
) -> dict[str, dict[str, float]]:
    """Calculate upload and download speeds in bytes per second."""

    speeds: dict[str, dict[str, float]] = {}

    # Prevent division by zero or invalid time intervals
    if elapsed <= 0:
        return speeds

    for name, stats in current.items():
        # Skip newly detected interfaces
        if name not in previous:
            continue

        previous_stats = previous[name]

        # Calculate transferred bytes
        sent_difference = stats["bytes_sent"] - previous_stats["bytes_sent"]

        received_difference = stats["bytes_received"] - previous_stats["bytes_received"]

        # Skip interfaces with reset traffic counters
        if sent_difference < 0 or received_difference < 0:
            continue

        # Calculate the average transfer rate
        speeds[name] = {
            "upload": sent_difference / elapsed,
            "download": received_difference / elapsed,
        }

    return speeds
