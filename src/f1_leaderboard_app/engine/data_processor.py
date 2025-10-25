"""Data processor for transforming raw API data."""

from typing import List, Dict, Any


class DataProcessor:
    """Processor for cleaning and transforming F1 data."""

    def process_standings(self, raw_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Process raw standings data into a clean format.
        
        Args:
            raw_data: Raw data from API.
            
        Returns:
            List of processed driver standings.
        """
        try:
            standings_table = raw_data["MRData"]["StandingsTable"]["StandingsLists"][0]
            driver_standings = standings_table["DriverStandings"]
            
            processed = []
            for standing in driver_standings:
                processed.append({
                    "position": int(standing["position"]),
                    "points": float(standing["points"]),
                    "wins": int(standing["wins"]),
                    "driver_id": standing["Driver"]["driverId"],
                    "driver_name": f"{standing['Driver']['givenName']} {standing['Driver']['familyName']}",
                    "constructor": standing["Constructors"][0]["name"],
                })
            
            return processed
        except (KeyError, IndexError) as e:
            raise ValueError(f"Failed to process standings data: {e}")

    def calculate_points_gap(self, standings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Calculate points gap from leader for each driver.
        
        Args:
            standings: Processed standings data.
            
        Returns:
            Standings with points gap added.
        """
        if not standings:
            return []
        
        leader_points = standings[0]["points"]
        
        for driver in standings:
            driver["points_gap"] = leader_points - driver["points"]
        
        return standings
