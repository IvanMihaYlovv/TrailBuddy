from rest_framework.exceptions import APIException
from rest_framework.views import exception_handler


class HikeMembershipConflict(APIException):
    status_code = 409
    default_detail = 'The action cannot be completed for this hike.'
    default_code = 'hike_membership_conflict'


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        response.data['status_code'] = response.status_code

    return response
