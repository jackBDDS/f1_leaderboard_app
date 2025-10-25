"""Core engine for managing leaderboard logic."""

from typing import List, Dict, Any
from ..client import F1ApiClient
from .data_processor import DataProcessor


class LeaderboardEngine:
    """Main engine for managing F1 leaderboard operations."""

    def __init__(self, api_client: F1ApiClient):
        """Initialize the leaderboard engine.
        
        Args:
            api_client: API client for fetching F1 data.
        """
        self.api_client = api_client
        self.data_processor = DataProcessor()
        self._cached_standings = None

    def get_current_leaderboard(self) -> List[Dict[str, Any]]:
        """Get the current F1 leaderboard.
        
        Returns:
            List of driver standings with processed data.
        """
        raw_data = self.api_client.get_current_standings()
        self._cached_standings = self.data_processor.process_standings(raw_data)
        return self._cached_standings

    def get_driver_stats(self, driver_id: str) -> Dict[str, Any]:
        """Get statistics for a specific driver.
        
        Args:
            driver_id: Driver identifier.
            
        Returns:
            Dictionary containing driver statistics.
        """
        if not self._cached_standings:
            self.get_current_leaderboard()
        
        for driver in self._cached_standings:
            if driver.get("driver_id") == driver_id:
                return driver
        
        return {}

    def refresh_data(self):
        """Refresh cached leaderboard data."""
        self._cached_standings = None
        self.get_current_leaderboard()
