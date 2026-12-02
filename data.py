from dungeon import Room, Floor
import json

def load_floors():
    with open("floor.json", "r") as file:
        map_data = json.load(file)

    floors = []
    
    for floor_data in map_data:
        rooms = {}

        for room_data in floor_data["rooms"]:
            room = Room(
                room_data["room_id"],
                room_data["description"],
                room_data["exits"],
                room_data["contents"],
                room_data["encounter_slot"]
            )
            rooms[room_data["room_id"]] = room