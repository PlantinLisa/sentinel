"""Unit tests for local network information collection."""

import socket
from types import SimpleNamespace
from unittest.mock import patch

import psutil

from sentinel.modules.system_overview import (
    get_network_info,
    get_network_traffic,
)

# ========================================
# NETWORK INTERFACE TESTS
# ========================================


def test_network_interface_information() -> None:
    """Verify IPv4, IPv6 and MAC address collection."""

    # Simulate network interface addresses
    addresses = {
        "eth0": [
            SimpleNamespace(
                family=socket.AF_INET,
                address="192.0.2.10",
                netmask="255.255.255.0",
            ),
            SimpleNamespace(
                family=socket.AF_INET6,
                address="2001:db8::10",
                netmask="ffff:ffff:ffff:ffff::",
            ),
            SimpleNamespace(
                family=psutil.AF_LINK,
                address="02:00:00:00:00:01",
                netmask=None,
            ),
        ]
    }

    # Simulate interface statistics
    statistics = {
        "eth0": SimpleNamespace(
            isup=True,
            speed=1000,
            mtu=1500,
        )
    }

    with (
        patch.object(
            psutil,
            "net_if_addrs",
            return_value=addresses,
        ),
        patch.object(
            psutil,
            "net_if_stats",
            return_value=statistics,
        ),
    ):
        result = get_network_info()

    assert result is not None

    assert result["eth0"] == {
        "is_up": True,
        "ipv4": [
            {
                "address": "192.0.2.10",
                "netmask": "255.255.255.0",
            }
        ],
        "ipv6": [
            {
                "address": "2001:db8::10",
                "netmask": "ffff:ffff:ffff:ffff::",
            }
        ],
        "mac_address": "02:00:00:00:00:01",
        "speed_mbps": 1000,
        "mtu": 1500,
    }


def test_network_interface_down() -> None:
    """Verify handling of an inactive network interface."""

    addresses = {"eth0": []}

    statistics = {
        "eth0": SimpleNamespace(
            isup=False,
            speed=0,
            mtu=1500,
        )
    }

    with (
        patch.object(
            psutil,
            "net_if_addrs",
            return_value=addresses,
        ),
        patch.object(
            psutil,
            "net_if_stats",
            return_value=statistics,
        ),
    ):
        result = get_network_info()

    assert result is not None
    assert result["eth0"]["is_up"] is False
    assert result["eth0"]["speed_mbps"] is None
    assert result["eth0"]["ipv4"] == []
    assert result["eth0"]["ipv6"] == []
    assert result["eth0"]["mac_address"] is None


def test_network_missing_statistics() -> None:
    """Verify handling of missing interface statistics."""

    with (
        patch.object(
            psutil,
            "net_if_addrs",
            return_value={"eth0": []},
        ),
        patch.object(
            psutil,
            "net_if_stats",
            return_value={},
        ),
    ):
        result = get_network_info()

    assert result is not None
    assert result["eth0"]["is_up"] is None
    assert result["eth0"]["speed_mbps"] is None
    assert result["eth0"]["mtu"] is None


def test_network_interface_error() -> None:
    """Verify handling of inaccessible network information."""

    with patch.object(
        psutil,
        "net_if_addrs",
        side_effect=OSError,
    ):
        result = get_network_info()

    assert result is None


def test_network_no_interfaces() -> None:
    """Verify behavior when no interfaces are available."""

    with (
        patch.object(
            psutil,
            "net_if_addrs",
            return_value={},
        ),
        patch.object(
            psutil,
            "net_if_stats",
            return_value={},
        ),
    ):
        result = get_network_info()

    assert result == {}


# ========================================
# NETWORK TRAFFIC TESTS
# ========================================


def test_network_traffic_collection() -> None:
    """Verify network traffic and error counter collection."""

    counters = {
        "eth0": SimpleNamespace(
            bytes_sent=10000,
            bytes_recv=50000,
            packets_sent=100,
            packets_recv=500,
            errin=2,
            errout=1,
            dropin=3,
            dropout=4,
        )
    }

    with patch.object(
        psutil,
        "net_io_counters",
        return_value=counters,
    ) as mock_counters:
        result = get_network_traffic()

    # Verify that per-interface counters were requested
    mock_counters.assert_called_once_with(pernic=True)

    assert result is not None

    assert result["eth0"] == {
        "bytes_sent": 10000,
        "bytes_received": 50000,
        "packets_sent": 100,
        "packets_received": 500,
        "errors_in": 2,
        "errors_out": 1,
        "dropped_in": 3,
        "dropped_out": 4,
    }


def test_network_traffic_error() -> None:
    """Verify handling of unavailable traffic counters."""

    with patch.object(
        psutil,
        "net_io_counters",
        side_effect=OSError,
    ):
        result = get_network_traffic()

    assert result is None


def test_network_traffic_empty() -> None:
    """Verify handling of empty traffic statistics."""

    with patch.object(
        psutil,
        "net_io_counters",
        return_value={},
    ):
        result = get_network_traffic()

    assert result == {}
