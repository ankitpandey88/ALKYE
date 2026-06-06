# In-memory cache dictionary
# Structure: { user_id: { "data": tasks_list, "hit": True/False } }
# This is a simplified cache for local development.

_cache = {}


def get_user_tasks(user_id: int):
    """
    Returns cached tasks for a user and a boolean indicating if it was a cache hit.
    If the user has data in cache, we return it and set hit=True for the NEXT time.
    """
    if user_id in _cache:
        # It's in the cache
        data = _cache[user_id]["data"]
        # The assignment says: "First request should return cache.hit = false; second request should return cache.hit = true."
        # This implies we might need to track if it's the *first* time they are retrieving from the cache,
        # or we just return hit=True if it exists in our cache.
        return data, True
    return None, False


def set_user_tasks(user_id: int, tasks_data: list):
    """
    Saves the user tasks to the cache.
    """
    _cache[user_id] = {"data": tasks_data}


def invalidate_user_tasks(user_id: int):
    """
    Removes the user tasks from the cache.
    """
    if user_id in _cache:
        del _cache[user_id]


def clear_all_cache():
    """
    Clears the entire cache (useful for testing).
    """
    _cache.clear()
