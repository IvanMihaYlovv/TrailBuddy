from trailbuddy.hikes.models import Hike
from trailbuddy.hikes.tasks import notify_organizer_about_new_participant


class HikeMembershipError(Exception):
    """Raised when a user cannot join or leave a hike."""
    pass


class HikeMembershipService:
    """
    Keeps the joining / leaving logic in one place,
    so both the web views and the REST API use the same rules.
    """

    def __init__(self, hike: Hike, user):
        self.__hike = hike
        self.__user = user

    @property
    def hike(self):
        return self.__hike

    def join(self):
        if self.__hike.is_owner(self.__user):
            raise HikeMembershipError('You are the organizer of this hike.')

        if self.__hike.is_participant(self.__user):
            raise HikeMembershipError('You have already joined this hike.')

        if not self.__hike.is_upcoming:
            raise HikeMembershipError('You can only join upcoming hikes.')

        if self.__hike.is_full:
            raise HikeMembershipError('Sorry, there are no free spots left.')

        self.__hike.participants.add(self.__user)
        notify_organizer_about_new_participant.delay(self.__hike.pk, self.__user.username)

    def leave(self):
        if not self.__hike.is_participant(self.__user):
            raise HikeMembershipError('You are not a participant in this hike.')

        self.__hike.participants.remove(self.__user)
