# F1 Leaderboard App

A Python application for displaying Formula 1 driver standings with a graphical user interface.

## Structure

- **Client**: Handles API communication to fetch F1 data
- **Engine**: Processes and manages leaderboard data
- **GUI**: Provides a tkinter-based user interface

## Installation

```bash
pip install -e .
```

## Development Installation

```bash
pip install -e ".[dev]"
```

## Usage

Run the application:

```bash
f1-leaderboard
```

Or run directly:

```bash
python -m f1_leaderboard_app.gui.main
```

## Testing

```bash
pytest
```

## Package Structure

```
src/f1_leaderboard_app/
├── __init__.py
├── client/
│   ├── __init__.py
│   └── api_client.py
├── engine/
│   ├── __init__.py
│   ├── leaderboard_engine.py
│   └── data_processor.py
└── gui/
    ├── __init__.py
    └── main.py
```

## Configuration

The project uses TOML configuration via `pyproject.toml` for package metadata, dependencies, and tool settings.
