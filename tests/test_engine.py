"""Tests for the engine module."""

import pytest
from f1_leaderboard_app.engine import DataProcessor


def test_data_processor_calculate_points_gap():
    """Test points gap calculation."""
    processor = DataProcessor()
    
    standings = [
        {"position": 1, "points": 100.0, "driver_name": "Driver A"},
        {"position": 2, "points": 85.0, "driver_name": "Driver B"},
        {"position": 3, "points": 70.0, "driver_name": "Driver C"},
    ]
    
    result = processor.calculate_points_gap(standings)
    
    assert result[0]["points_gap"] == 0.0
    assert result[1]["points_gap"] == 15.0
    assert result[2]["points_gap"] == 30.0


def test_data_processor_empty_standings():
    """Test handling of empty standings."""
    processor = DataProcessor()
    result = processor.calculate_points_gap([])
    assert result == []
