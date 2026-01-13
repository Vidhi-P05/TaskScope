from rest_framework import serializers
from .services import AnalyticsService


class OverviewAnalyticsSerializer(serializers.Serializer):
    """
    Serializer for overview analytics response
    """
    summary = serializers.DictField()
    status_distribution = serializers.ListField()
    priority_distribution = serializers.ListField(required=False)
    team_performance = serializers.ListField(required=False)


class UserPerformanceSerializer(serializers.Serializer):
    """
    Serializer for user performance analytics
    """
    id = serializers.IntegerField()
    username = serializers.CharField()
    email = serializers.EmailField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    role = serializers.CharField()
    tasks_assigned = serializers.IntegerField()
    tasks_completed = serializers.IntegerField()
    tasks_created = serializers.IntegerField(required=False)
    avg_completion_time = serializers.DurationField(required=False)
    avg_completion_time_hours = serializers.FloatField(required=False)


class TaskDistributionSerializer(serializers.Serializer):
    """
    Serializer for task distribution analytics
    """
    by_assignee = serializers.ListField(required=False)
    by_creator = serializers.ListField(required=False)
    by_priority = serializers.ListField(required=False)
    by_status = serializers.ListField(required=False)
    status_timeline = serializers.ListField(required=False)


class OverdueTasksSerializer(serializers.Serializer):
    """
    Serializer for overdue tasks analytics
    """
    summary = serializers.DictField()
    overdue_tasks = serializers.ListField()


class OverdueTaskDetailSerializer(serializers.Serializer):
    """
    Serializer for individual overdue task details
    """
    id = serializers.IntegerField()
    title = serializers.CharField()
    assigned_to = serializers.CharField()
    priority = serializers.CharField()
    due_date = serializers.DateTimeField()
    days_overdue = serializers.IntegerField()
