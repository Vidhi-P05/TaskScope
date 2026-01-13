from rest_framework import permissions


class CanViewAnalytics(permissions.BasePermission):
    """
    Base permission for analytics access
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated


class CanViewSystemAnalytics(permissions.BasePermission):
    """
    Only admins can view system-wide analytics
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_admin


class CanViewTeamAnalytics(permissions.BasePermission):
    """
    Admins and managers can view team analytics
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.is_admin or request.user.is_manager
        )


class CanViewPersonalAnalytics(permissions.BasePermission):
    """
    All authenticated users can view personal analytics
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated
