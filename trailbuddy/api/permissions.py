from rest_framework import permissions


class IsOwnerOrModeratorOrReadOnly(permissions.BasePermission):
    """Everyone can read. Only the owner (or a moderator) can change or delete."""
    message = 'Only the owner of this object can change it.'

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True

        return obj.can_be_managed_by(request.user)
