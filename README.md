# Sentinel

![Tests](https://github.com/PlantinLisa/sentinel/actions/workflows/tests.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Linux-FCC624?logo=linux&logoColor=black)
![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![License](https://img.shields.io/badge/License-MIT-green)

A modular, terminal-based Linux security toolkit built with Python.

Sentinel combines real-time system monitoring, network statistics
and an interactive terminal interface. The project is being
developed with a focus on defensive security, modular architecture
and automated testing.

## Preview

### Main Menu

![Sentinel Main Menu](docs/screenshots/main-menu.png)

### System Overview

Real-time monitoring of CPU, memory, storage, battery and network resources.

![System Overview](docs/screenshots/system-overview.png)

### Network Monitoring

Switch between cumulative network traffic and live transfer
speeds using the `n` key.

![Network Monitoring](docs/screenshots/network-monitoring.png)

> Dashboard screenshots use simulated data to protect system
> and network privacy.

## Features

### System Monitoring

- Operating system and kernel information
- CPU utilization and frequency monitoring
- RAM and swap usage
- Filesystem usage
- Battery health, charging status and cycle count
- System uptime

### Network Monitoring

- Local network interface detection
- IPv4 and IPv6 address collection
- Network traffic statistics
- Real-time upload and download speeds
- Interface status monitoring

### Terminal Interface

- Responsive terminal layout
- Interactive keyboard navigation
- Vim-style navigation
- Color-coded resource indicators
- Automatic refresh with pause and resume functionality

## Installation

### Requirements

- Linux
- Python 3.14 (locally tested)
- Git

### Clone the repository

```bash
git clone https://github.com/PlantinLisa/sentinel.git
cd sentinel
```

### Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Run Sentinel

```bash
python main.py
```

## Keyboard Controls

### Main Menu

| Key | Action |
| --- | --- |
| ↑ / ↓ | Navigate |
| j / k | Vim-style navigation |
| 0–6 | Select menu option |
| Enter | Open selected module |
| Esc / q | Exit Sentinel |

### System Overview

| Key | Action |
| --- | --- |
| p | Pause or resume monitoring |
| r | Refresh manually |
| n | Toggle network display mode |
| ↑ / ↓ | Scroll |
| j / k | Vim-style scrolling |
| Home / End | Jump to top or bottom |
| Esc / q | Return to main menu |

## Testing

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run the test suite:

```bash
python -m pytest -v
```

Generate a coverage report:

```bash
python -m pytest --cov=sentinel --cov-report=term-missing
```

The test suite includes unit tests, mocked system resources,
boundary value analysis, regression tests and simulated
keyboard interactions.

GitHub Actions is configured to run automated tests with
a minimum coverage requirement of 80%.

## Technologies

| Technology | Purpose |
| --- | --- |
| Python | Application development |
| Rich | Terminal rendering |
| prompt_toolkit | Interactive keyboard navigation |
| psutil | System and network monitoring |
| pytest | Automated testing |
| pytest-cov | Code coverage analysis |
| GitHub Actions | Continuous integration |

## Roadmap

- [x] Interactive terminal interface
- [x] Real-time system monitoring
- [x] Network traffic monitoring
- [x] Automated testing
- [x] CI workflow configuration
- [ ] File integrity monitoring
- [ ] Security log analysis
- [ ] Local security auditing
- [ ] Security report generation
- [ ] Application settings

## Security and Privacy

Sentinel is designed for local system administration and
defensive security monitoring.

The current monitoring module operates without root privileges
on supported systems. Generated reports, logs and runtime data
are excluded from version control by default.

## Project Status

Sentinel is under active development. System Overview is
currently implemented. Additional security modules are planned.

## License

This project is licensed under the MIT License.
See the [LICENSE](LICENSE) file for details.
