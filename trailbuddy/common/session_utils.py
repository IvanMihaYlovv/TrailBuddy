class RecentlyViewedTrails:
    """Keeps the ids of the last viewed trails in the session (works for anonymous users too)."""
    SESSION_KEY = 'recently_viewed_trails'
    MAX_ITEMS = 4

    def __init__(self, request):
        self.session = request.session

    def get_ids(self):
        return self.session.get(self.SESSION_KEY, [])

    def add(self, trail_pk: int):
        ids = [pk for pk in self.get_ids() if pk != trail_pk]
        ids.insert(0, trail_pk)
        self.session[self.SESSION_KEY] = ids[:self.MAX_ITEMS]

    def clear(self):
        self.session.pop(self.SESSION_KEY, None)
