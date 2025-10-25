"""API Client for fetching F1 data from external sources."""

from typing import Dict, Any, Optional
import requests


class F1ApiClient:
    """Client for interacting with F1 data APIs."""

    def __init__(self, base_url: Optional[str] = None):
        """Initialize the F1 API client.
        
        Args:
            base_url: Base URL for the API. Defaults to a common F1 API.
        """
        self.base_url = base_url or "https://ergast.com/api/f1"
        self.session = requests.Session()

    def get_current_standings(self, season: Optional[str] = "current") -> Dict[str, Any]:
        """Fetch current driver standings.
        
        Args:
            season: Season year or 'current' for the current season.
            
        Returns:
            Dictionary containing standings data.
        """
        url = f"{self.base_url}/{season}/driverStandings.json"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()

    def get_race_results(self, season: str, round_num: int) -> Dict[str, Any]:
        """Fetch race results for a specific race.
        
        Args:
            season: Season year.
            round_num: Race round number.
            
        Returns:
            Dictionary containing race results.
        """
        url = f"{self.base_url}/{season}/{round_num}/results.json"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()

    def close(self):
        """Close the session."""
        self.session.close()
