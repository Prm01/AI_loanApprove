import redis
r = redis.Redis(host='localhost', port=6379, db=0)

def save_message(session_id, message):
    r.rpush(f"chat:{session_id}", message)

def get_messages(session_id):
    return r.lrange(f"chat:{session_id}", 0, -1)
