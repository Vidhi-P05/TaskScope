from django.db.models import Count, Avg, Q, F, DurationField, ExpressionWrapper, Sum
from django.utils import timezone
from django.db.models.functions import Coalesce, TruncDay, TruncWeek, TruncMonth
from datetime import timedelta
from tasks.models import Task
from users.models import User


class AnalyticsService:
    """
    Service class for handling all analytics data aggregation.
    Separates business logic from views for better maintainability.
    """
    
    @staticmethod
    def get_overview_analytics(user):
        """
        Get overview analytics based on user role
        """
        if user.is_admin:
            return AnalyticsService._get_admin_overview()
        elif user.is_manager:
            return AnalyticsService._get_manager_overview(user)
        else:
            return AnalyticsService._get_user_overview(user)
    
    @staticmethod
    def _get_admin_overview():
        """
        Admin can see all analytics across the system
        """
        now = timezone.now()
        thirty_days_ago = now - timedelta(days=30)
        
        # Basic task counts
        total_tasks = Task.objects.count()
        completed_tasks = Task.objects.filter(status='COMPLETED').count()
        pending_tasks = Task.objects.filter(status__in=['TODO', 'IN_PROGRESS']).count()
        overdue_tasks = Task.objects.filter(
            due_date__lt=now,
            status__in=['TODO', 'IN_PROGRESS']
        ).count()
        
        # Tasks by status
        status_distribution = Task.objects.values('status').annotate(
            count=Count('id')
        ).order_by('status')
        
        # Tasks by priority
        priority_distribution = Task.objects.values('priority').annotate(
            count=Count('id')
        ).order_by('-priority')
        
        # Recent activity (last 30 days)
        recent_tasks = Task.objects.filter(created_at__gte=thirty_days_ago).count()
        recent_completions = Task.objects.filter(
            status='COMPLETED',
            updated_at__gte=thirty_days_ago
        ).count()
        
        # Average completion time
        avg_completion_time = Task.objects.filter(
            status='COMPLETED',
            updated_at__gte=thirty_days_ago
        ).annotate(
            completion_time=ExpressionWrapper(
                F('updated_at') - F('created_at'),
                output_field=DurationField()
            )
        ).aggregate(
            avg_time=Avg('completion_time')
        )['avg_time']
        
        return {
            'summary': {
                'total_tasks': total_tasks,
                'completed_tasks': completed_tasks,
                'pending_tasks': pending_tasks,
                'overdue_tasks': overdue_tasks,
                'completion_rate': round((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0, 2),
                'recent_activity': {
                    'tasks_created_last_30_days': recent_tasks,
                    'tasks_completed_last_30_days': recent_completions,
                },
                'avg_completion_time_hours': round(avg_completion_time.total_seconds() / 3600, 2) if avg_completion_time else 0,
            },
            'status_distribution': list(status_distribution),
            'priority_distribution': list(priority_distribution),
        }
    
    @staticmethod
    def _get_manager_overview(manager):
        """
        Manager can see analytics for tasks they created and assigned
        """
        now = timezone.now()
        thirty_days_ago = now - timedelta(days=30)
        
        # Tasks created by manager or assigned by manager
        manager_tasks = Task.objects.filter(
            Q(created_by=manager) | Q(assigned_to__isnull=False)
        ).distinct()
        
        total_tasks = manager_tasks.count()
        completed_tasks = manager_tasks.filter(status='COMPLETED').count()
        pending_tasks = manager_tasks.filter(status__in=['TODO', 'IN_PROGRESS']).count()
        overdue_tasks = manager_tasks.filter(
            due_date__lt=now,
            status__in=['TODO', 'IN_PROGRESS']
        ).count()
        
        # Status and priority distribution
        status_distribution = manager_tasks.values('status').annotate(
            count=Count('id')
        ).order_by('status')
        
        priority_distribution = manager_tasks.values('priority').annotate(
            count=Count('id')
        ).order_by('-priority')
        
        # Team performance
        team_performance = Task.objects.filter(
            created_by=manager
        ).values('assigned_to__username').annotate(
            total_tasks=Count('id'),
            completed_tasks=Count('id', filter=Q(status='COMPLETED')),
            avg_completion_time=Avg(
                ExpressionWrapper(
                    F('updated_at') - F('created_at'),
                    output_field=DurationField()
                ),
                filter=Q(status='COMPLETED')
            )
        ).filter(assigned_to__isnull=False).order_by('-completed_tasks')
        
        return {
            'summary': {
                'total_tasks': total_tasks,
                'completed_tasks': completed_tasks,
                'pending_tasks': pending_tasks,
                'overdue_tasks': overdue_tasks,
                'completion_rate': round((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0, 2),
            },
            'status_distribution': list(status_distribution),
            'priority_distribution': list(priority_distribution),
            'team_performance': list(team_performance),
        }
    
    @staticmethod
    def _get_user_overview(user):
        """
        User can only see their personal analytics
        """
        now = timezone.now()
        thirty_days_ago = now - timedelta(days=30)
        
        user_tasks = Task.objects.filter(assigned_to=user)
        
        total_tasks = user_tasks.count()
        completed_tasks = user_tasks.filter(status='COMPLETED').count()
        pending_tasks = user_tasks.filter(status__in=['TODO', 'IN_PROGRESS']).count()
        overdue_tasks = user_tasks.filter(
            due_date__lt=now,
            status__in=['TODO', 'IN_PROGRESS']
        ).count()
        
        # Status and priority distribution
        status_distribution = user_tasks.values('status').annotate(
            count=Count('id')
        ).order_by('status')
        
        priority_distribution = user_tasks.values('priority').annotate(
            count=Count('id')
        ).order_by('-priority')
        
        # Recent activity
        recent_tasks = user_tasks.filter(created_at__gte=thirty_days_ago).count()
        recent_completions = user_tasks.filter(
            status='COMPLETED',
            updated_at__gte=thirty_days_ago
        ).count()
        
        # Average completion time
        avg_completion_time = user_tasks.filter(
            status='COMPLETED'
        ).annotate(
            completion_time=ExpressionWrapper(
                F('updated_at') - F('created_at'),
                output_field=DurationField()
            )
        ).aggregate(
            avg_time=Avg('completion_time')
        )['avg_time']
        
        return {
            'summary': {
                'total_tasks': total_tasks,
                'completed_tasks': completed_tasks,
                'pending_tasks': pending_tasks,
                'overdue_tasks': overdue_tasks,
                'completion_rate': round((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0, 2),
                'recent_activity': {
                    'tasks_assigned_last_30_days': recent_tasks,
                    'tasks_completed_last_30_days': recent_completions,
                },
                'avg_completion_time_hours': round(avg_completion_time.total_seconds() / 3600, 2) if avg_completion_time else 0,
            },
            'status_distribution': list(status_distribution),
            'priority_distribution': list(priority_distribution),
        }
    
    @staticmethod
    def get_user_performance_analytics(user):
        """
        Get user performance analytics
        """
        if user.is_admin:
            return AnalyticsService._get_all_user_performance()
        elif user.is_manager:
            return AnalyticsService._get_team_user_performance(user)
        else:
            return AnalyticsService._get_personal_performance(user)
    
    @staticmethod
    def _get_all_user_performance():
        """
        Admin can see performance of all users
        """
        return User.objects.filter(
            Q(assigned_tasks__isnull=False) | Q(created_tasks__isnull=False)
        ).annotate(
            tasks_assigned=Count('assigned_tasks'),
            tasks_completed=Count('assigned_tasks', filter=Q(assigned_tasks__status='COMPLETED')),
            tasks_created=Count('created_tasks'),
            avg_completion_time=Avg(
                ExpressionWrapper(
                    F('assigned_tasks__updated_at') - F('assigned_tasks__created_at'),
                    output_field=DurationField()
                ),
                filter=Q(assigned_tasks__status='COMPLETED')
            )
        ).values(
            'id', 'username', 'email', 'first_name', 'last_name', 'role',
            'tasks_assigned', 'tasks_completed', 'tasks_created', 'avg_completion_time'
        ).order_by('-tasks_completed')
    
    @staticmethod
    def _get_team_user_performance(manager):
        """
        Manager can see performance of users they manage
        """
        return User.objects.filter(
            Q(assigned_tasks__created_by=manager) |
            Q(created_tasks__created_by=manager)
        ).distinct().annotate(
            tasks_assigned=Count('assigned_tasks', filter=Q(assigned_tasks__created_by=manager)),
            tasks_completed=Count('assigned_tasks', filter=Q(assigned_tasks__status='COMPLETED', assigned_tasks__created_by=manager)),
            avg_completion_time=Avg(
                ExpressionWrapper(
                    F('assigned_tasks__updated_at') - F('assigned_tasks__created_at'),
                    output_field=DurationField()
                ),
                filter=Q(assigned_tasks__status='COMPLETED', assigned_tasks__created_by=manager)
            )
        ).values(
            'id', 'username', 'email', 'first_name', 'last_name', 'role',
            'tasks_assigned', 'tasks_completed', 'avg_completion_time'
        ).order_by('-tasks_completed')
    
    @staticmethod
    def _get_personal_performance(user):
        """
        User can see their own performance
        """
        user_tasks = Task.objects.filter(assigned_to=user)
        
        return [{
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'role': user.role,
            'tasks_assigned': user_tasks.count(),
            'tasks_completed': user_tasks.filter(status='COMPLETED').count(),
            'avg_completion_time_hours': round(
                user_tasks.filter(status='COMPLETED').annotate(
                    completion_time=ExpressionWrapper(
                        F('updated_at') - F('created_at'),
                        output_field=DurationField()
                    )
                ).aggregate(avg_time=Avg('completion_time'))['avg_time'].total_seconds() / 3600, 2
            ) if user_tasks.filter(status='COMPLETED').exists() else 0,
        }]
    
    @staticmethod
    def get_task_distribution_analytics(user):
        """
        Get task distribution analytics
        """
        if user.is_admin:
            return AnalyticsService._get_admin_task_distribution()
        elif user.is_manager:
            return AnalyticsService._get_manager_task_distribution(user)
        else:
            return AnalyticsService._get_user_task_distribution(user)
    
    @staticmethod
    def _get_admin_task_distribution():
        """
        Admin can see task distribution across all users
        """
        # Distribution by assignee
        by_assignee = Task.objects.values('assigned_to__username').annotate(
            count=Count('id')
        ).filter(assigned_to__isnull=False).order_by('-count')
        
        # Distribution by creator
        by_creator = Task.objects.values('created_by__username').annotate(
            count=Count('id')
        ).order_by('-count')
        
        # Distribution by status over time (last 30 days)
        now = timezone.now()
        thirty_days_ago = now - timedelta(days=30)
        
        status_timeline = Task.objects.filter(
            created_at__gte=thirty_days_ago
        ).annotate(
            date=TruncDay('created_at')
        ).values('date', 'status').annotate(
            count=Count('id')
        ).order_by('date', 'status')
        
        return {
            'by_assignee': list(by_assignee),
            'by_creator': list(by_creator),
            'status_timeline': list(status_timeline),
        }
    
    @staticmethod
    def _get_manager_task_distribution(manager):
        """
        Manager can see task distribution for their team
        """
        # Distribution by assignee (for tasks created by manager)
        by_assignee = Task.objects.filter(
            created_by=manager
        ).values('assigned_to__username').annotate(
            count=Count('id')
        ).filter(assigned_to__isnull=False).order_by('-count')
        
        # Distribution by priority
        by_priority = Task.objects.filter(
            created_by=manager
        ).values('priority').annotate(
            count=Count('id')
        ).order_by('-priority')
        
        return {
            'by_assignee': list(by_assignee),
            'by_priority': list(by_priority),
        }
    
    @staticmethod
    def _get_user_task_distribution(user):
        """
        User can see their task distribution
        """
        user_tasks = Task.objects.filter(assigned_to=user)
        
        # Distribution by status
        by_status = user_tasks.values('status').annotate(
            count=Count('id')
        ).order_by('status')
        
        # Distribution by priority
        by_priority = user_tasks.values('priority').annotate(
            count=Count('id')
        ).order_by('-priority')
        
        return {
            'by_status': list(by_status),
            'by_priority': list(by_priority),
        }
    
    @staticmethod
    def get_overdue_tasks_analytics(user):
        """
        Get overdue tasks analytics
        """
        now = timezone.now()
        
        if user.is_admin:
            overdue_tasks = Task.objects.filter(
                due_date__lt=now,
                status__in=['TODO', 'IN_PROGRESS']
            )
        elif user.is_manager:
            overdue_tasks = Task.objects.filter(
                due_date__lt=now,
                status__in=['TODO', 'IN_PROGRESS'],
                created_by=user
            )
        else:
            overdue_tasks = Task.objects.filter(
                due_date__lt=now,
                status__in=['TODO', 'IN_PROGRESS'],
                assigned_to=user
            )
        
        # Group overdue tasks by days overdue
        overdue_by_days = []
        for task in overdue_tasks:
            days_overdue = (now - task.due_date).days
            overdue_by_days.append({
                'id': task.id,
                'title': task.title,
                'assigned_to': task.assigned_to.username if task.assigned_to else 'Unassigned',
                'priority': task.priority,
                'due_date': task.due_date,
                'days_overdue': days_overdue,
            })
        
        # Sort by days overdue (most overdue first)
        overdue_by_days.sort(key=lambda x: x['days_overdue'], reverse=True)
        
        # Summary statistics
        total_overdue = len(overdue_by_days)
        critical_overdue = len([t for t in overdue_by_days if t['days_overdue'] > 7])
        high_priority_overdue = len([t for t in overdue_by_days if t['priority'] == 'HIGH'])
        
        return {
            'summary': {
                'total_overdue_tasks': total_overdue,
                'critical_overdue_tasks': critical_overdue,
                'high_priority_overdue_tasks': high_priority_overdue,
            },
            'overdue_tasks': overdue_by_days[:50],  # Limit to 50 for performance
        }
