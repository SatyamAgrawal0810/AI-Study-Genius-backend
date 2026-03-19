import redis
import json
from dotenv import load_dotenv
import os

load_dotenv()

# Redis connection
redis_client = redis.Redis(
    host='localhost',
    port=6379,
    db=0,
    decode_responses=True
)

def test_redis():
    try:
        redis_client.ping()
        return True
    except:
        return False

# Cache set karo
def set_cache(key: str, value: dict, expiry: int = 3600):
    redis_client.setex(key, expiry, json.dumps(value))

# Cache get karo
def get_cache(key: str):
    data = redis_client.get(key)
    if data:
        return json.loads(data)
    return None

# Cache delete karo
def delete_cache(key: str):
    redis_client.delete(key)

# Quiz Battle Room banao
def create_battle_room(room_id: str, host_id: int, topic: str):
    room_data = {
        "room_id": room_id,
        "host_id": host_id,
        "topic": topic,
        "players": [],
        "status": "waiting",
        "questions": [],
        "scores": {}
    }
    redis_client.setex(f"battle:{room_id}", 3600, json.dumps(room_data))
    return room_data

# Battle Room get karo
def get_battle_room(room_id: str):
    data = redis_client.get(f"battle:{room_id}")
    if data:
        return json.loads(data)
    return None

# Battle Room update karo
def update_battle_room(room_id: str, room_data: dict):
    redis_client.setex(f"battle:{room_id}", 3600, json.dumps(room_data))

# Study Group banao
def create_study_group(group_id: str, host_id: int, topic: str):
    group_data = {
        "group_id": group_id,
        "host_id": host_id,
        "topic": topic,
        "members": [host_id],
        "messages": [],
        "shared_notes": "",
        "status": "active"
    }
    redis_client.setex(f"group:{group_id}", 86400, json.dumps(group_data))
    return group_data

# Study Group get karo
def get_study_group(group_id: str):
    data = redis_client.get(f"group:{group_id}")
    if data:
        return json.loads(data)
    return None

# Study Group update karo
def update_study_group(group_id: str, group_data: dict):
    redis_client.setex(f"group:{group_id}", 86400, json.dumps(group_data))