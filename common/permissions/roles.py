from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    message = "Only administrators can perform this action."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == "ADMIN"
        )


class IsManager(BasePermission):
    message = "Only managers and administrators can perform this action."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role in ["ADMIN", "MANAGER"]
        )


class IsStaffOrAbove(BasePermission):
    message = "You do not have permission to perform this action."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role in [
                "ADMIN",
                "MANAGER",
                "STAFF",
            ]
        )


class IsOwnerOrAdmin(BasePermission):
    message = "You can only access your own resources."

    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False

        if request.user.role == "ADMIN":
            return True

        return (
            getattr(obj, "created_by_id", None)
            == request.user.id
        )
