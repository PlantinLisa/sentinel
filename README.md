# Sentinel

A modular, terminal-based Linux security toolkit written in Python.

Sentinel is designed to help Linux users monitor system integrity,
analyze security logs, and review local security configurations
through a unified terminal interface.

## Project Status

🚧 Currently under development.

## Planned Features

- System resource monitoring
- SHA-256 file integrity monitoring
- Security log analysis
- Local security auditing
- Security report generation
- Configurable application settings

## Technologies

- Python
- Rich
- psutil
- pytest
- Git

## Installation

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Development

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

## Security

Sentinel is intended for defensive security monitoring and
local system administration.

Generated reports, logs, and runtime data are excluded from
version control by default.

## License

To be determined.
