from dataclasses import dataclass
from typing import Dict, Optional

@dataclass
class Event:
    points_to_position: Dict[int, int]
    type: str

    def copy(self):
        return Event(self.points_to_position.copy(), self.type)

class CompetitionStandings:
    def __init__(self, existing_standings: Optional[Dict[str, int]] = None):
        self._standings = {i: v for i, v in enumerate(existing_standings.values())} if existing_standings is not None else {}
        self._id_to_name = {i: v for i, v in enumerate(existing_standings.keys())} if existing_standings is not None else {}

    def insert_competitor(self, competitor_name, current_points=0):
        new_id = len(self._standings)
        self._standings[new_id] = current_points
        self._id_to_name[new_id] = competitor_name
    
    def remove_competitor(self, competitor_id):
        if competitor_id in self._standings:
            del self._standings[competitor_id]
            del self._id_to_name[competitor_id]
    
    def update_points(self, competitor_id, points):
        self._standings[competitor_id] = self._standings.get(competitor_id, 0) + points
    
    def distribute_event_points(self, position_to_points: Dict[int, int], competitors: Dict[int, int], ascending: bool = False):
        sorted_competitors = sorted(competitors.items(), key=lambda x: x[1], reverse=not ascending)
        for (competitor_id, _), (_, points) in zip(sorted_competitors, position_to_points.items()):
            self.update_points(competitor_id, points)
    
    def copy(self):
        return CompetitionStandings({self._id_to_name[k]: v for k, v in self._standings.items()})

    def get_ordered_standings(self, ascending: bool = False) -> tuple[tuple[int, int]]:
        return tuple((k, v) for k, v in sorted(self._standings.items(), key=lambda x: x[1], reverse=not ascending))

    def get_standing_position(self, competitor_id):
        return self.get_ordered_standings().index((competitor_id, self._standings[competitor_id]))

    def get_ordered_standings_named(self) -> tuple[tuple[str, int]]:
        return tuple((self._id_to_name[k], v) for k, v in self.get_ordered_standings())


def distribute_points(goal: str, target_competitor: int, event: Event, current_order: CompetitionStandings):
    if goal == 'max':
        points_for_target = event.points_to_position.pop(next(iter(event.points_to_position)))
        current_order.update_points(target_competitor, points_for_target)
        remaining_competitors = {k: v for k, v in current_order._standings.items() if k != target_competitor}
        current_order.distribute_event_points(event.points_to_position, remaining_competitors, ascending=True)
    elif goal == 'min':
        points_for_target = event.points_to_position.popitem()[1]
        current_order.update_points(target_competitor, points_for_target)
        remaining_competitors = {k: v for k, v in current_order._standings.items() if k != target_competitor}
        current_order.distribute_event_points(event.points_to_position, remaining_competitors, ascending=False)
    return current_order


def get_upper_limit_order(target_competitor, current_order, events_remaining):
    events_remaining = events_remaining.copy()
    tmp_order = current_order.copy()
    for event in events_remaining:
        distribute_points('max', target_competitor, event, tmp_order)
    return tmp_order


def get_lower_limit_order(target_competitor, current_order, events_remaining):
    events_remaining = events_remaining.copy()
    tmp_order = current_order.copy()
    for event in events_remaining:
        distribute_points('min', target_competitor, event, tmp_order)
    return tmp_order



def drivers_results_for_position(driver_id: int, desired_position: int, current_order: CompetitionStandings, events_remaining: list[Event]):
    best_case = get_upper_limit_order(driver_id, current_order, events_remaining)
    worst_case = get_lower_limit_order(driver_id, current_order, events_remaining)

    if best_case.get_standing_position(driver_id) >= desired_position:
        print(f"Driver can still achieve position {desired_position} in best case scenario.")
    else:
        print(f"Driver cannot achieve position {desired_position} in best case scenario.")

    if worst_case.get_standing_position(driver_id) <= desired_position:
        print(f"Driver can be pushed down to position {desired_position} in worst case scenarios.")
    else:
        print(f"Driver is already too high up to achieve the desired position {desired_position}.")
