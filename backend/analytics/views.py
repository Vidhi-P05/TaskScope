from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.utils import timezone
from django.db.models import Count, Avg, Q, F, DurationField, ExpressionWrapper
from tasks.models import Task
from .services import AnalyticsService
from .permissions import CanViewAnalytics, CanViewTeamAnalytics, CanViewPersonalAnalytics
from .serializers import (
    OverviewAnalyticsSerializer,
    UserPerformanceSerializer,
    TaskDistributionSerializer,
    OverdueTasksSerializer
)


class AnalyticsPagination(PageNumberPagination):
    """
    Custom pagination for analytics endpoints
    """
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


@api_view(['GET'])
@permission_classes([CanViewAnalytics])
def overview_analytics(request):
    """
    Get overview analytics based on user role
    """
    try:
        analytics_data = AnalyticsService.get_overview_analytics(request.user)
        serializer = OverviewAnalyticsSerializer(data=analytics_data)
        
        if serializer.is_valid():
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response(
                {'error': 'Analytics data validation failed', 'details': serializer.errors},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    except Exception as e:
        return Response(
            {'error': 'Failed to generate overview analytics', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([CanViewAnalytics])
def user_performance_analytics(request):
    """
    Get user performance analytics based on user role
    """
    try:
        performance_data = AnalyticsService.get_user_performance_analytics(request.user)
        
        # Convert duration fields to hours for better frontend consumption
        if isinstance(performance_data, list):
            for user_data in performance_data:
                if 'avg_completion_time' in user_data and user_data['avg_completion_time']:
                    user_data['avg_completion_time_hours'] = round(
                        user_data['avg_completion_time'].total_seconds() / 3600, 2
                    )
                    del user_data['avg_completion_time']
        
        serializer = UserPerformanceSerializer(performance_data, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response(
            {'error': 'Failed to generate user performance analytics', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([CanViewAnalytics])
def task_distribution_analytics(request):
    """
    Get task distribution analytics based on user role
    """
    try:
        distribution_data = AnalyticsService.get_task_distribution_analytics(request.user)
        serializer = TaskDistributionSerializer(data=distribution_data)
        
        if serializer.is_valid():
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response(
                {'error': 'Task distribution data validation failed', 'details': serializer.errors},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    except Exception as e:
        return Response(
            {'error': 'Failed to generate task distribution analytics', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([CanViewAnalytics])
def overdue_tasks_analytics(request):
    """
    Get overdue tasks analytics based on user role
    """
    try:
        overdue_data = AnalyticsService.get_overdue_tasks_analytics(request.user)
        serializer = OverdueTasksSerializer(data=overdue_data)
        
        if serializer.is_valid():
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response(
                {'error': 'Overdue tasks data validation failed', 'details': serializer.errors},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    except Exception as e:
        return Response(
            {'error': 'Failed to generate overdue tasks analytics', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([CanViewTeamAnalytics])
def productivity_metrics(request):
    """
    Get productivity metrics for managers and admins
    """
    try:
        user = request.user
        now = timezone.now()
        
        # Define time periods
        last_7_days = now - timezone.timedelta(days=7)
        last_30_days = now - timezone.timedelta(days=30)
        last_90_days = now - timezone.timedelta(days=90)
        
        if user.is_admin:
            # Admin sees system-wide metrics
            base_queryset = Task.objects.all()
        else:
            # Manager sees metrics for tasks they created
            base_queryset = Task.objects.filter(created_by=user)
        
        # Calculate metrics for different time periods
        metrics = {}
        
        for period_name, start_date in [
            ('last_7_days', last_7_days),
            ('last_30_days', last_30_days),
            ('last_90_days', last_90_days),
        ]:
            period_tasks = base_queryset.filter(created_at__gte=start_date)
            
            metrics[period_name] = {
                'tasks_created': period_tasks.count(),
                'tasks_completed': period_tasks.filter(status='COMPLETED').count(),
                'completion_rate': round(
                    (period_tasks.filter(status='COMPLETED').count() / period_tasks.count() * 100)
                    if period_tasks.count() > 0 else 0, 2
                ),
                'avg_tasks_per_day': round(period_tasks.count() / 7, 2) if period_name == 'last_7_days' else 
                                 round(period_tasks.count() / 30, 2) if period_name == 'last_30_days' else
                                 round(period_tasks.count() / 90, 2),
            }
        
        # Trend analysis (comparing periods)
        if metrics['last_7_days']['tasks_created'] > 0:
            metrics['trend'] = {
                'productivity_trend': 'increasing' if metrics['last_7_days']['tasks_created'] > metrics['last_30_days']['avg_tasks_per_day'] else 'decreasing',
                'completion_trend': 'improving' if metrics['last_7_days']['completion_rate'] > metrics['last_30_days']['completion_rate'] else 'declining',
            }
        
        return Response(metrics, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response(
            {'error': 'Failed to generate productivity metrics', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([CanViewPersonalAnalytics])
def personal_analytics(request):
    """
    Get personal analytics for the current user
    """
    try:
        user = request.user
        now = timezone.now()
        
        # Personal task metrics
        user_tasks = Task.objects.filter(assigned_to=user)
        
        # Current workload
        current_workload = {
            'total_assigned': user_tasks.count(),
            'todo': user_tasks.filter(status='TODO').count(),
            'in_progress': user_tasks.filter(status='IN_PROGRESS').count(),
            'completed': user_tasks.filter(status='COMPLETED').count(),
            'overdue': user_tasks.filter(
                due_date__lt=now,
                status__in=['TODO', 'IN_PROGRESS']
            ).count(),
        }
        
        # Performance metrics
        completed_tasks = user_tasks.filter(status='COMPLETED')
        if completed_tasks.exists():
            avg_completion_time = completed_tasks.annotate(
                completion_time=ExpressionWrapper(
                    F('updated_at') - F('created_at'),
                    output_field=DurationField()
                )
            ).aggregate(avg_time=Avg('completion_time'))['avg_time']
            
            performance_metrics = {
                'avg_completion_time_hours': round(avg_completion_time.total_seconds() / 3600, 2),
                'total_completed': completed_tasks.count(),
                'completion_rate': round((completed_tasks.count() / user_tasks.count() * 100) if user_tasks.count() > 0 else 0, 2),
            }
        else:
            performance_metrics = {
                'avg_completion_time_hours': 0,
                'total_completed': 0,
                'completion_rate': 0,
            }
        
        # Recent activity
        thirty_days_ago = now - timezone.timedelta(days=30)
        recent_activity = {
            'tasks_assigned_last_30_days': user_tasks.filter(created_at__gte=thirty_days_ago).count(),
            'tasks_completed_last_30_days': completed_tasks.filter(updated_at__gte=thirty_days_ago).count(),
        }
        
        return Response({
            'current_workload': current_workload,
            'performance_metrics': performance_metrics,
            'recent_activity': recent_activity,
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response(
            {'error': 'Failed to generate personal analytics', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
