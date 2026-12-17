"""Loads floors and encounters from JSON files."""

import json
from dungeon import Room, Floor, Encounter
from errors import InvalidFloorError


def load_encounters(path="encounters.json"):
    """Reads encounters.json and returns a list of Encounter objects.
    
    Primary Author: Matthew De Leon
    Claimed Techniques: 4
    
    Args:
        path: path to the floor JSON file
    
    Returns:
        Encounter: A list of encounter objects 
        """
    with open(path, "r", encoding="utf-8") as file:
        encounter_data = json.load(file)
    return [
        Encounter(e["name"], e["difficulty"], e["reward"], e["alertness"],
                  e["floors"], e.get("is_boss", False))
        for e in encounter_data
    ]


def load_floors(path="floors.json", encounters=None):
    """Reads floor.json and returns a list of Floor objects, sorted by floor number.

    Primary Author: Matthew De Leon
    Claimed Techniques: 12
    Args:
        path: path to the floor JSON file
        encounters: list of Encounter objects, used to find each floor's boss by name

    Raises:
        KeyError: if an exit points to a room that doesn't exist
        InvalidFloorError: if a floor fails Floor.validate() or names a boss that doesn't exist
    """
    with open(path, "r", encoding="utf-8") as file:
        map_data = json.load(file)

    by_name = {e.name: e for e in (encounters or [])}
    floors = []
    for floor_data in map_data:
        rooms = {}
        for room_data in floor_data["rooms"]:
            room = Room(
                room_data["room_id"],
                room_data["description"],
                room_data["exits"],
                room_data["contents"],
                room_data["encounter_slot"],
            )
            rooms[room.room_id] = room

        for room in rooms.values():
            for direction, target in room.exits.items():
                if target not in rooms:
                    raise KeyError(f"{room.room_id} exit '{direction}' points to missing room {target}")

        boss_name = floor_data.get("boss")
        boss = by_name.get(boss_name) if boss_name else None
        if boss_name and encounters is not None and boss is None:
            raise InvalidFloorError(
                f"Floor {floor_data['number']} names the boss '{boss_name}', "
                f"but there is no encounter with that name.")
        floor = Floor(
            floor_data["number"],
            floor_data["name"],
            rooms,
            floor_data["start_room"],
            floor_data["time_limit"],
            boss,
        )
        floor.validate(has_boss=bool(boss_name))
        floors.append(floor)
    return sorted(floors, key=lambda f: f.number)