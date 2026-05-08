# app/services/redis_service.py

import redis
import json

# ==========================================
# REDIS CONNECTION
# ==========================================
r = redis.Redis(
    host="localhost",
    port=6379,
    db=0,
    decode_responses=True
)

# ==========================================
# STORE MESSAGE
# ==========================================
def store_message(session_id, role, message):

    try:
        key = f"chat:{session_id}"

        data = {
            "role": role,
            "message": message
        }

        r.rpush(key, json.dumps(data))

        # Auto expire in 7 days
        r.expire(key, 604800)

        # Keep only latest 20 messages
        r.ltrim(key, -20, -1)

    except Exception as e:
        print("Redis Store Error:", e)


# ==========================================
# GET MESSAGES
# ==========================================
def get_messages(session_id):

    try:
        key = f"chat:{session_id}"

        messages = r.lrange(key, 0, -1)

        return [
            json.loads(msg)
            for msg in messages
        ]

    except Exception as e:
        print("Redis Read Error:", e)
        return []


# ==========================================
# CLEAR SESSION
# ==========================================
def clear_messages(session_id):

    try:
        key = f"chat:{session_id}"
        r.delete(key)

    except Exception as e:
        print("Redis Delete Error:", e)


# ==========================================
# CONNECTION TEST
# ==========================================
def redis_health():

    try:
        return r.ping()

    except Exception:
        return False

