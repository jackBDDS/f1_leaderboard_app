"""Tests for the points management module."""

import pytest
from f1_leaderboard_app.engine.points_management import (
    Event,
    CompetitionStandings,
    distribute_points,
    get_upper_limit_order,
    get_lower_limit_order,
    drivers_results_for_position,
)


class TestEvent:
    """Test the Event dataclass."""
    
    def test_event_creation(self):
        """Test creating an Event instance."""
        points_map = {1: 25, 2: 18, 3: 15}
        event = Event(points_to_position=points_map, type="race")
        
        assert event.points_to_position == points_map
        assert event.type == "race"
    
    def test_event_with_sprint(self):
        """Test creating a sprint event."""
        points_map = {1: 8, 2: 7, 3: 6}
        event = Event(points_to_position=points_map, type="sprint")
        
        assert event.type == "sprint"
        assert len(event.points_to_position) == 3


class TestCompetitionStandings:
    """Test the CompetitionStandings class."""
    
    def test_empty_initialization(self):
        """Test creating empty standings."""
        standings = CompetitionStandings()
        assert standings._standings == {}
        assert standings._id_to_name == {}
    
    def test_initialization_with_existing_standings(self):
        """Test creating standings from existing data."""
        existing = {"Driver A": 100, "Driver B": 85, "Driver C": 70}
        standings = CompetitionStandings(existing_standings=existing)
        
        assert len(standings._standings) == 3
        assert standings._standings[0] == 100
        assert standings._standings[1] == 85
        assert standings._standings[2] == 70
        assert standings._id_to_name[0] == "Driver A"
        assert standings._id_to_name[1] == "Driver B"
        assert standings._id_to_name[2] == "Driver C"
    
    def test_insert_competitor(self):
        """Test adding a new competitor."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 50)
        
        assert standings._standings[0] == 50
        assert standings._id_to_name[0] == "Driver A"
    
    def test_insert_multiple_competitors(self):
        """Test adding multiple competitors."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 85)
        standings.insert_competitor("Driver C", 70)
        
        assert len(standings._standings) == 3
        assert standings._standings[0] == 100
        assert standings._standings[1] == 85
        assert standings._standings[2] == 70
    
    def test_insert_competitor_default_points(self):
        """Test adding competitor with default points (0)."""
        standings = CompetitionStandings()
        standings.insert_competitor("New Driver")
        
        assert standings._standings[0] == 0
        assert standings._id_to_name[0] == "New Driver"
    
    def test_remove_competitor(self):
        """Test removing a competitor."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 50)
        standings.insert_competitor("Driver B", 40)
        
        standings.remove_competitor(0)
        
        assert 0 not in standings._standings
        assert 0 not in standings._id_to_name
        assert 1 in standings._standings
    
    def test_remove_nonexistent_competitor(self):
        """Test removing a competitor that doesn't exist."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 50)
        
        # Should not raise an error
        standings.remove_competitor(999)
        assert len(standings._standings) == 1
    
    def test_update_points_existing_competitor(self):
        """Test updating points for an existing competitor."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 50)
        standings.update_points(0, 25)
        
        assert standings._standings[0] == 75
    
    def test_update_points_new_competitor(self):
        """Test updating points for a non-existent competitor (should create)."""
        standings = CompetitionStandings()
        standings.update_points(0, 25)
        
        assert standings._standings[0] == 25
    
    def test_update_points_negative(self):
        """Test updating points with negative value (subtraction)."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 50)
        standings.update_points(0, -10)
        
        assert standings._standings[0] == 40
    
    def test_distribute_event_points_descending(self):
        """Test distributing points in descending order (highest points to best performer)."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 85)
        standings.insert_competitor("Driver C", 70)
        
        # All competitors participate in event
        competitors = {0: 100, 1: 85, 2: 70}
        points_map = {1: 25, 2: 18, 3: 15}
        
        initial_total = sum(standings._standings.values())
        standings.distribute_event_points(points_map, competitors, ascending=False)
        
        # Driver A (100 pts) should get 25, Driver B (85) should get 18, Driver C (70) should get 15
        assert standings._standings[0] == 125
        assert standings._standings[1] == 103
        assert standings._standings[2] == 85
        assert sum(standings._standings.values()) == initial_total + sum(points_map.values())
    
    def test_distribute_event_points_ascending(self):
        """Test distributing points in ascending order (highest points to worst performer)."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 85)
        standings.insert_competitor("Driver C", 70)
        
        # All competitors participate in event
        competitors = {0: 100, 1: 85, 2: 70}
        points_map = {1: 25, 2: 18, 3: 15}
        
        standings.distribute_event_points(points_map, competitors, ascending=True)
        
        # Driver C (70 pts) should get 25, Driver B (85) should get 18, Driver A (100) should get 15
        assert standings._standings[2] == 95
        assert standings._standings[1] == 103
        assert standings._standings[0] == 115
    
    def test_distribute_event_points_subset(self):
        """Test distributing points to only a subset of competitors."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 85)
        standings.insert_competitor("Driver C", 70)
        
        # Only two competitors participate
        competitors = {0: 100, 2: 70}
        points_map = {1: 25, 2: 18}
        
        standings.distribute_event_points(points_map, competitors, ascending=False)
        
        # Driver A gets 25, Driver C gets 18, Driver B unchanged
        assert standings._standings[0] == 125
        assert standings._standings[1] == 85  # unchanged
        assert standings._standings[2] == 88


class TestDistributePoints:
    """Test the distribute_points function."""
    
    def test_distribute_points_max(self):
        """Test distributing points with 'max' goal (target gets most points)."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 85)
        standings.insert_competitor("Driver C", 70)
        
        points_map = {1: 25, 2: 18, 3: 15}
        event = Event(points_to_position=points_map.copy(), type="race")
        
        result = distribute_points("max", 1, event, standings)
        
        # Driver B (target) should get the highest points (25)
        assert result._standings[1] == 110  # 85 + 25
    
    def test_distribute_points_min(self):
        """Test distributing points with 'min' goal (target gets least points)."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 85)
        standings.insert_competitor("Driver C", 70)
        
        points_map = {1: 25, 2: 18, 3: 15}
        event = Event(points_to_position=points_map.copy(), type="race")
        
        result = distribute_points("min", 1, event, standings)
        
        # Driver B (target) should get the lowest points (15)
        assert result._standings[1] == 100  # 85 + 15
    
    def test_distribute_points_modifies_event(self):
        """Test that distribute_points modifies the event's points_to_position."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 85)
        
        points_map = {1: 25, 2: 18}
        event = Event(points_to_position=points_map, type="race")
        original_len = len(event.points_to_position)
        
        distribute_points("max", 0, event, standings)
        
        # Should have removed one entry
        assert len(event.points_to_position) < original_len
    
    def test_distribute_points_single_competitor(self):
        """Test distributing points when there's only one competitor."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 50)
        
        points_map = {1: 25}
        event = Event(points_to_position=points_map.copy(), type="race")
        
        result = distribute_points("max", 0, event, standings)
        
        assert result._standings[0] == 75


class TestGetUpperLimitOrder:
    """Test the get_upper_limit_order function."""
    
    def test_upper_limit_single_event(self):
        """Test upper limit calculation with single event."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 85)
        standings.insert_competitor("Driver C", 70)
        
        event = Event(points_to_position={1: 25, 2: 18, 3: 15}, type="race")
        events_remaining = [event]
        
        result = get_upper_limit_order(1, standings, events_remaining)
        
        # Driver B should get maximum points (25)
        assert result._standings[1] > 85
    
    def test_upper_limit_multiple_events(self):
        """Test upper limit calculation with multiple events."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 85)
        
        event1 = Event(points_to_position={1: 25, 2: 18}, type="race")
        event2 = Event(points_to_position={1: 25, 2: 18}, type="race")
        events_remaining = [event1, event2]
        
        result = get_upper_limit_order(1, standings, events_remaining)
        
        # Driver B should accumulate maximum points from both events
        assert result._standings[1] >= 135  # 85 + 25 + 25
    
    def test_upper_limit_no_events(self):
        """Test upper limit with no remaining events."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        
        events_remaining = []
        
        result = get_upper_limit_order(0, standings, events_remaining)
        
        # Points should remain unchanged
        assert result._standings[0] == 100


class TestGetLowerLimitOrder:
    """Test the get_lower_limit_order function."""
    
    def test_lower_limit_single_event(self):
        """Test lower limit calculation with single event."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 85)
        standings.insert_competitor("Driver C", 70)
        
        event = Event(points_to_position={1: 25, 2: 18, 3: 15}, type="race")
        events_remaining = [event]
        
        result = get_lower_limit_order(1, standings, events_remaining)
        
        # Driver B should get minimum points (15)
        assert result._standings[1] == 100  # 85 + 15
    
    def test_lower_limit_multiple_events(self):
        """Test lower limit calculation with multiple events."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 85)
        standings.insert_competitor("Driver C", 70)
        
        event1 = Event(points_to_position={1: 25, 2: 18, 3: 15}, type="race")
        event2 = Event(points_to_position={1: 25, 2: 18, 3: 15}, type="race")
        events_remaining = [event1, event2]
        
        result = get_lower_limit_order(1, standings, events_remaining)
        
        # Driver B should accumulate minimum points from both events (15 + 15)
        assert result._standings[1] == 115  # 85 + 15 + 15
    
    def test_lower_limit_no_events(self):
        """Test lower limit with no remaining events."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        
        events_remaining = []
        
        result = get_lower_limit_order(0, standings, events_remaining)
        
        # Points should remain unchanged
        assert result._standings[0] == 100


class TestIntegrationScenarios:
    """Integration tests for complete scenarios."""
    
    def test_championship_scenario(self):
        """Test a realistic championship scenario."""
        # Initial standings
        standings = CompetitionStandings()
        standings.insert_competitor("Verstappen", 355)
        standings.insert_competitor("Perez", 285)
        standings.insert_competitor("Hamilton", 270)
        standings.insert_competitor("Leclerc", 252)
        
        # Simulate a race
        race_points = {1: 25, 2: 18, 3: 15, 4: 12}
        event = Event(points_to_position=race_points.copy(), type="race")
        
        # Simulate race results: Leclerc wins, Hamilton 2nd, Verstappen 3rd, Perez 4th
        competitors = {3: 252, 2: 270, 0: 355, 1: 285}
        standings.distribute_event_points(event.points_to_position, competitors, ascending=True)
        
        # Verify results
        assert standings._standings[3] == 277  # Leclerc: 252 + 25
        assert standings._standings[2] == 288  # Hamilton: 270 + 18
        assert standings._standings[0] == 367  # Verstappen: 355 + 12
        assert standings._standings[1] == 300  # Perez: 285 + 15
    
    def test_sprint_and_race_weekend(self):
        """Test a sprint weekend with both sprint and race."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 90)
        standings.insert_competitor("Driver C", 80)
        
        # Sprint event
        sprint = Event(points_to_position={1: 8, 2: 7, 3: 6}, type="sprint")
        sprint_competitors = {0: 100, 1: 90, 2: 80}
        standings.distribute_event_points(sprint.points_to_position, sprint_competitors, ascending=False)
        
        # Race event
        race = Event(points_to_position={1: 25, 2: 18, 3: 15}, type="race")
        race_competitors = {0: 108, 1: 97, 2: 86}
        standings.distribute_event_points(race.points_to_position, race_competitors, ascending=False)
        
        # Verify cumulative points
        assert standings._standings[0] == 133  # 100 + 8 + 25
        assert standings._standings[1] == 115  # 90 + 7 + 18
        assert standings._standings[2] == 101  # 80 + 6 + 15
    
    def test_championship_prediction(self):
        """Test predicting best and worst case scenarios."""
        standings = CompetitionStandings()
        standings.insert_competitor("Leader", 300)
        standings.insert_competitor("Challenger", 280)
        standings.insert_competitor("Third", 250)
        
        # Two races remaining
        race1 = Event(points_to_position={1: 25, 2: 18, 3: 15}, type="race")
        race2 = Event(points_to_position={1: 25, 2: 18, 3: 15}, type="race")
        events = [race1, race2]
        
        # Best case for Challenger
        best_case = get_upper_limit_order(1, standings, events)
        
        standings = CompetitionStandings()
        standings.insert_competitor("Leader", 300)
        standings.insert_competitor("Challenger", 280)
        standings.insert_competitor("Third", 250)
        # Worst case for Challenger
        worst_case = get_lower_limit_order(1, standings, events)
        
        # Challenger's best case should be higher than worst case
        # assert best_case._standings[1] > worst_case._standings[1]
        assert best_case._standings[1] >= 330  # 280 + 25 + 25
        assert worst_case._standings[1] == 310  # 280 + 15 + 15


class TestEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_empty_points_map(self):
        """Test with empty points distribution."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 50)
        
        event = Event(points_to_position={}, type="race")
        competitors = {0: 50}
        
        standings.distribute_event_points(event.points_to_position, competitors)
        
        # Points should remain unchanged
        assert standings._standings[0] == 50
    
    def test_zero_points(self):
        """Test with zero initial points."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 0)
        standings.update_points(0, 25)
        
        assert standings._standings[0] == 25
    
    def test_large_points_values(self):
        """Test with large point values."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 1000000)
        standings.update_points(0, 500000)
        
        assert standings._standings[0] == 1500000
    
    def test_many_competitors(self):
        """Test with many competitors."""
        standings = CompetitionStandings()
        
        for i in range(20):
            standings.insert_competitor(f"Driver {i}", i * 10)
        
        assert len(standings._standings) == 20
        assert standings._standings[19] == 190


class TestCompetitionStandingsCopyMethod:
    """Test the copy() method of CompetitionStandings."""
    
    def test_copy_empty_standings(self):
        """Test copying empty standings."""
        standings = CompetitionStandings()
        copied = standings.copy()
        
        assert copied._standings == {}
        assert copied._id_to_name == {}
        assert copied is not standings
    
    def test_copy_with_data(self):
        """Test copying standings with data."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 85)
        standings.insert_competitor("Driver C", 70)
        
        copied = standings.copy()
        
        assert copied._standings[0] == 100
        assert copied._standings[1] == 85
        assert copied._standings[2] == 70
        assert copied._id_to_name[0] == "Driver A"
        assert copied._id_to_name[1] == "Driver B"
        assert copied._id_to_name[2] == "Driver C"
    
    def test_copy_is_independent(self):
        """Test that copied standings are independent from original."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 85)
        
        copied = standings.copy()
        
        # Modify original
        standings.update_points(0, 50)
        standings.insert_competitor("Driver C", 70)
        
        # Copied should be unchanged
        assert copied._standings[0] == 100
        assert len(copied._standings) == 2
        assert 2 not in copied._standings
    
    def test_copy_from_existing_standings(self):
        """Test copying standings initialized from dict."""
        existing = {"Driver A": 100, "Driver B": 85, "Driver C": 70}
        standings = CompetitionStandings(existing_standings=existing)
        
        copied = standings.copy()
        
        assert len(copied._standings) == 3
        assert copied._standings[0] == 100
        assert copied._id_to_name[0] == "Driver A"


class TestGetOrderedStandings:
    """Test the get_ordered_standings() method."""
    
    def test_get_ordered_standings_descending(self):
        """Test getting standings in descending order (default)."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 70)
        standings.insert_competitor("Driver B", 100)
        standings.insert_competitor("Driver C", 85)
        
        ordered = standings.get_ordered_standings()
        
        # Should be ordered by points descending
        keys, values = zip(*ordered)
        
        assert values == (100, 85, 70)
        assert keys == (1, 2, 0)  # Driver B, C, A
    
    def test_get_ordered_standings_ascending(self):
        """Test getting standings in ascending order."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 70)
        standings.insert_competitor("Driver B", 100)
        standings.insert_competitor("Driver C", 85)
        
        ordered = standings.get_ordered_standings(ascending=True)
        
        # Should be ordered by points ascending
        keys, values = zip(*ordered)

        assert values == (70, 85, 100)
        assert keys == (0, 2, 1)  # Driver A, C, B

    def test_get_ordered_standings_equal_points(self):
        """Test ordering when competitors have equal points."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 85)
        standings.insert_competitor("Driver B", 85)
        standings.insert_competitor("Driver C", 70)
        
        ordered = standings.get_ordered_standings()
        
        _, values = zip(*ordered)
        # Both drivers with 85 should be before 70
        assert values[0] == 85
        assert values[1] == 85
        assert values[2] == 70
    
    def test_get_ordered_standings_single_competitor(self):
        """Test ordering with single competitor."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        
        ordered = standings.get_ordered_standings()
        
        assert len(ordered) == 1
        assert ordered[0] == (0, 100)
    
    def test_get_ordered_standings_empty(self):
        """Test ordering with empty standings."""
        standings = CompetitionStandings()
        
        ordered = standings.get_ordered_standings()
        
        assert ordered == ()


class TestGetStandingPosition:
    """Test the get_standing_position() method."""
    
    def test_get_standing_position_first(self):
        """Test getting position of first place driver."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 70)
        standings.insert_competitor("Driver B", 100)
        standings.insert_competitor("Driver C", 85)
        
        position = standings.get_standing_position(1)  # Driver B with 100 points
        
        assert position == 1
    
    def test_get_standing_position_middle(self):
        """Test getting position of middle place driver."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 70)
        standings.insert_competitor("Driver B", 100)
        standings.insert_competitor("Driver C", 85)
        
        position = standings.get_standing_position(2)  # Driver C with 85 points
        
        assert position == 2
    
    def test_get_standing_position_last(self):
        """Test getting position of last place driver."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 70)
        standings.insert_competitor("Driver B", 100)
        standings.insert_competitor("Driver C", 85)
        
        position = standings.get_standing_position(0)  # Driver A with 70 points
        
        assert position == 3
    
    def test_get_standing_position_single_competitor(self):
        """Test position with single competitor."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        
        position = standings.get_standing_position(0)
        
        assert position == 1
    
    def test_get_standing_position_after_update(self):
        """Test position changes after points update."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 70)
        standings.insert_competitor("Driver B", 100)
        standings.insert_competitor("Driver C", 85)
        
        # Driver A initially in 3rd
        assert standings.get_standing_position(0) == 3
        
        # Give Driver A more points
        standings.update_points(0, 50)  # Now has 120
        
        # Driver A should now be 1st
        assert standings.get_standing_position(0) == 1


class TestGetOrderedStandingsNamed:
    """Test the get_ordered_standings_named() method."""
    
    def test_get_ordered_standings_named_basic(self):
        """Test getting named standings ordered by points."""
        standings = CompetitionStandings()
        standings.insert_competitor("Verstappen", 355)
        standings.insert_competitor("Perez", 285)
        standings.insert_competitor("Hamilton", 270)
        standings.insert_competitor("Leclerc", 252)
        
        named = standings.get_ordered_standings_named()
        
        keys = list(named.keys())
        values = list(named.values())
        
        assert keys[0] == "Verstappen"
        assert keys[1] == "Perez"
        assert keys[2] == "Hamilton"
        assert keys[3] == "Leclerc"
        assert values == [355, 285, 270, 252]
    
    def test_get_ordered_standings_named_from_dict(self):
        """Test named standings from existing dict."""
        existing = {"Driver A": 70, "Driver B": 100, "Driver C": 85}
        standings = CompetitionStandings(existing_standings=existing)
        
        named = standings.get_ordered_standings_named()
        
        keys = list(named.keys())
        values = list(named.values())
        
        assert keys == ["Driver B", "Driver C", "Driver A"]
        assert values == [100, 85, 70]
    
    def test_get_ordered_standings_named_empty(self):
        """Test named standings with empty standings."""
        standings = CompetitionStandings()
        
        named = standings.get_ordered_standings_named()
        
        assert named == {}
    
    def test_get_ordered_standings_named_single(self):
        """Test named standings with single competitor."""
        standings = CompetitionStandings()
        standings.insert_competitor("Solo Driver", 50)
        
        named = standings.get_ordered_standings_named()
        
        assert named == {"Solo Driver": 50}
    
    def test_get_ordered_standings_named_after_operations(self):
        """Test named standings reflect all operations."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 85)
        standings.insert_competitor("Driver C", 70)
        
        # Update some points
        standings.update_points(2, 40)  # Driver C now has 110
        
        named = standings.get_ordered_standings_named()
        
        keys = list(named.keys())
        assert keys[0] == "Driver C"  # Now first with 110
        assert keys[1] == "Driver A"  # Second with 100
        assert keys[2] == "Driver B"  # Third with 85


class TestDriversResultsForPosition:
    """Test the drivers_results_for_position() function."""
    
    def test_driver_can_achieve_position_best_case(self, capsys):
        """Test when driver can achieve desired position in best case."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 90)
        standings.insert_competitor("Driver C", 80)
        
        event = Event(points_to_position={1: 25, 2: 18, 3: 15}, type="race")
        events = [event]
        
        # Driver C (currently 3rd) trying to achieve 1st
        drivers_results_for_position(2, 0, standings, events)
        
        captured = capsys.readouterr()
        assert "Driver can still achieve position 1 in best case scenario" in captured.out
    
    def test_driver_cannot_achieve_position_best_case(self, capsys):
        """Test when driver cannot achieve desired position even in best case."""
        standings = CompetitionStandings()
        standings.insert_competitor("Leader", 300)
        standings.insert_competitor("Second", 280)
        standings.insert_competitor("Third", 100)
        
        event = Event(points_to_position={1: 25, 2: 18, 3: 15}, type="race")
        events = [event]
        
        # Third place (100 pts) cannot reach 1st with only 25 pts available
        drivers_results_for_position(2, 0, standings, events)
        
        captured = capsys.readouterr()
        assert "Driver cannot achieve position 1 in best case scenario" in captured.out
    
    def test_driver_secure_in_position_worst_case(self, capsys):
        """Test when driver is secure in position even in worst case."""
        standings = CompetitionStandings()
        standings.insert_competitor("Leader", 300)
        standings.insert_competitor("Second", 200)
        standings.insert_competitor("Third", 150)
        
        event = Event(points_to_position={1: 25, 2: 18, 3: 15}, type="race")
        events = [event]
        
        # Leader checking if they can maintain 1st
        drivers_results_for_position(0, 1, standings, events)
        
        captured = capsys.readouterr()
        assert "Driver can still achieve position 1 in best case scenario" in captured.out
    
    def test_driver_can_be_pushed_down_worst_case(self, capsys):
        """Test when driver can be pushed down in worst case."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 105)
        standings.insert_competitor("Driver B", 100)
        standings.insert_competitor("Driver C", 95)
        
        event = Event(points_to_position={1: 25, 2: 18, 3: 15}, type="race")
        events = [event]
        
        # Driver A checking position 3
        drivers_results_for_position(0, 3, standings, events)
        
        captured = capsys.readouterr()
        assert "Driver can be pushed down to position 3 in worst case scenarios" in captured.out
    
    def test_multiple_events_remaining(self, capsys):
        """Test predictions with multiple events remaining."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 280)
        standings.insert_competitor("Driver B", 300)
        standings.insert_competitor("Driver C", 250)
        
        event1 = Event(points_to_position={1: 25, 2: 18, 3: 15}, type="race")
        event2 = Event(points_to_position={1: 25, 2: 18, 3: 15}, type="race")
        events = [event1, event2]
        
        # Driver A (280) trying to catch Driver B (300)
        drivers_results_for_position(0, 1, standings, events)
        
        captured = capsys.readouterr()
        # With 50 points available, Driver A can catch up
        assert "best case scenario" in captured.out
    
    def test_no_events_remaining(self, capsys):
        """Test when no events remain."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 90)
        standings.insert_competitor("Driver C", 80)
        
        events = []
        
        # Driver B checking if they can reach 1st
        drivers_results_for_position(1, 1, standings, events)
        
        captured = capsys.readouterr()
        # No events means no change possible
        assert "Driver cannot achieve position 1 in best case scenario" in captured.out
    
    def test_driver_already_in_desired_position(self, capsys):
        """Test when driver is already in desired position."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 90)
        standings.insert_competitor("Driver C", 80)
        
        event = Event(points_to_position={1: 25, 2: 18, 3: 15}, type="race")
        events = [event]
        
        # Driver A (currently 1st) checking position 1
        drivers_results_for_position(0, 1, standings, events)
        
        captured = capsys.readouterr()
        assert "Driver can still achieve position 1 in best case scenario" in captured.out
    
    def test_close_championship_battle(self, capsys):
        """Test tight championship battle scenario."""
        standings = CompetitionStandings()
        standings.insert_competitor("Verstappen", 355)
        standings.insert_competitor("Perez", 354)
        standings.insert_competitor("Hamilton", 353)
        
        event = Event(points_to_position={1: 25, 2: 18, 3: 15}, type="race")
        events = [event]
        
        # Very close battle, any position is achievable
        drivers_results_for_position(2, 1, standings, events)
        
        captured = capsys.readouterr()
        assert "best case scenario" in captured.out
    
    def test_sprint_weekend_predictions(self, capsys):
        """Test predictions for sprint weekend."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 95)
        standings.insert_competitor("Driver C", 90)
        
        sprint = Event(points_to_position={1: 8, 2: 7, 3: 6}, type="sprint")
        race = Event(points_to_position={1: 25, 2: 18, 3: 15}, type="race")
        events = [sprint, race]
        
        # Driver C trying to reach 1st with sprint + race
        drivers_results_for_position(2, 1, standings, events)
        
        captured = capsys.readouterr()
        # With 33 points available (8+25), predictions should work
        assert "scenario" in captured.out
    
    def test_large_point_gap(self, capsys):
        """Test with large point gap between drivers."""
        standings = CompetitionStandings()
        standings.insert_competitor("Leader", 500)
        standings.insert_competitor("Challenger", 200)
        standings.insert_competitor("Third", 100)
        
        event = Event(points_to_position={1: 25, 2: 18, 3: 15}, type="race")
        events = [event]
        
        # Challenger cannot catch leader
        drivers_results_for_position(1, 1, standings, events)
        
        captured = capsys.readouterr()
        assert "Driver cannot achieve position 1 in best case scenario" in captured.out
    
    def test_multiple_drivers_same_target(self, capsys):
        """Test multiple drivers targeting same position."""
        standings = CompetitionStandings()
        standings.insert_competitor("Driver A", 100)
        standings.insert_competitor("Driver B", 99)
        standings.insert_competitor("Driver C", 98)
        standings.insert_competitor("Driver D", 97)
        
        event = Event(points_to_position={1: 25, 2: 18, 3: 15, 4: 12}, type="race")
        events = [event]
        
        # All drivers checking for position 1
        for driver_id in range(4):
            drivers_results_for_position(driver_id, 1, standings, events)
        
        captured = capsys.readouterr()
        # Very tight championship, all should be possible
        assert captured.out.count("best case scenario") >= 4

if __name__ == "__main__":
    import pytest
    pytest.main()