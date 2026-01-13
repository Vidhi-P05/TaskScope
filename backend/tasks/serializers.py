from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Task

User = get_user_model()


class TaskSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source='assigned_to.get_full_name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)
    days_remaining = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'status', 'priority', 'due_date',
            'assigned_to', 'assigned_to_name', 'created_by', 'created_by_name',
            'created_at', 'updated_at', 'is_overdue', 'days_remaining'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
    
    def validate_due_date(self, value):
        if value and value < timezone.now():
            raise serializers.ValidationError('Due date cannot be in the past')
        return value
    
    def validate_assigned_to(self, value):
        if value and not value.is_active:
            raise serializers.ValidationError('Cannot assign task to inactive user')
        return value
    
    def validate_status(self, value):
        valid_transitions = {
            'TODO': ['IN_PROGRESS', 'COMPLETED'],
            'IN_PROGRESS': ['COMPLETED', 'TODO'],
            'COMPLETED': ['TODO', 'IN_PROGRESS'],
        }
        
        # If updating an existing task, check status transition
        if self.instance and self.instance.status != value:
            current_status = self.instance.status
            if value not in valid_transitions.get(current_status, []):
                raise serializers.ValidationError(
                    f'Invalid status transition from {current_status} to {value}'
                )
        return value
    
    def create(self, validated_data):
        # Set created_by to current user
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class TaskCreateSerializer(TaskSerializer):
    class Meta(TaskSerializer.Meta):
        fields = [
            'title', 'description', 'priority', 'due_date', 'assigned_to'
        ]
    
    def validate_assigned_to(self, value):
        if value:
            # Only admins and managers can assign tasks
            user = self.context['request'].user
            if not (user.is_admin or user.is_manager):
                if value != user:
                    raise serializers.ValidationError(
                        'You can only assign tasks to yourself'
                    )
        return super().validate_assigned_to(value)


class TaskUpdateSerializer(TaskSerializer):
    class Meta(TaskSerializer.Meta):
        fields = [
            'title', 'description', 'status', 'priority', 'due_date', 'assigned_to'
        ]
    
    def validate_assigned_to(self, value):
        user = self.context['request'].user
        
        # Only admins and managers can change assignment
        if not (user.is_admin or user.is_manager):
            if self.instance and self.instance.assigned_to != value:
                raise serializers.ValidationError(
                    'You cannot change task assignment'
                )
        
        return super().validate_assigned_to(value)


class TaskListSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source='assigned_to.get_full_name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Task
        fields = [
            'id', 'title', 'status', 'priority', 'due_date',
            'assigned_to_name', 'created_by_name', 'is_overdue'
        ]


class TaskAssignSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['assigned_to']
    
    def validate_assigned_to(self, value):
        if value and not value.is_active:
            raise serializers.ValidationError('Cannot assign task to inactive user')
        return value
