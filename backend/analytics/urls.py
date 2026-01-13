from django.urls import path
from . import views

urlpatterns = [
    path('overview/', views.overview_analytics, name='overview-analytics'),
    path('user-performance/', views.user_performance_analytics, name='user-performance-analytics'),
    path('task-distribution/', views.task_distribution_analytics, name='task-distribution-analytics'),
    path('overdue-tasks/', views.overdue_tasks_analytics, name='overdue-tasks-analytics'),
    path('productivity-metrics/', views.productivity_metrics, name='productivity-metrics'),
    path('personal/', views.personal_analytics, name='personal-analytics'),
]
