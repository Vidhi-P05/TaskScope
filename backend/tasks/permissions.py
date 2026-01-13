from rest_framework import permissions
from .models import Task


class IsAdminOrManager(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.is_admin or request.user.is_manager
        )


class IsTaskOwnerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Allow task creator and assigned user to edit
        return (
            obj.created_by == request.user or 
            obj.assigned_to == request.user
        )


class IsAdminOrTaskCreator(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.is_admin:
            return True
        return obj.created_by == request.user


class CanAssignTask(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.is_admin or request.user.is_manager
        )


class CanViewTask(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        # Admins and managers can view all tasks
        if request.user.is_admin or request.user.is_manager:
            return True
        
        # Regular users can only view their assigned tasks or tasks they created
        return (
            obj.assigned_to == request.user or 
            obj.created_by == request.user
        )


class CanUpdateTaskStatus(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        # Admins and managers can update any task
        if request.user.is_admin or request.user.is_manager:
            return True
        
        # Regular users can only update status of assigned tasks
        if obj.assigned_to == request.user:
            # Only allow status updates for regular users
            allowed_fields = ['status']
            return all(field in allowed_fields for field in request.data.keys())
        
        return False
