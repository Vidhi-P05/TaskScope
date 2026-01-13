from django.urls import path
from . import views

urlpatterns = [
    path('', views.TaskListCreateView.as_view(), name='task-list-create'),
    path('<int:pk>/', views.TaskDetailView.as_view(), name='task-detail'),
    path('<int:pk>/assign/', views.TaskAssignView.as_view(), name='task-assign'),
    path('<int:pk>/update-status/', views.update_task_status, name='update-task-status'),
    path('my-tasks/', views.MyTasksView.as_view(), name='my-tasks'),
    path('created-by-me/', views.CreatedTasksView.as_view(), name='created-tasks'),
    path('statistics/', views.task_statistics, name='task-statistics'),
]
