from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Q
from .models import Task
from .serializers import (
    TaskSerializer, 
    TaskCreateSerializer, 
    TaskUpdateSerializer,
    TaskListSerializer,
    TaskAssignSerializer
)
from .permissions import (
    IsAdminOrManager,
    IsTaskOwnerOrReadOnly,
    CanViewTask,
    CanUpdateTaskStatus
)


class TaskListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'priority', 'assigned_to']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'due_date', 'priority', 'status']
    ordering = ['-created_at']
    
    def get_queryset(self):
        user = self.request.user
        queryset = Task.objects.select_related('assigned_to', 'created_by')
        
        if user.is_admin or user.is_manager:
            # Admins and managers can see all tasks
            return queryset
        else:
            # Regular users can only see their assigned tasks or tasks they created
            return queryset.filter(
                Q(assigned_to=user) | Q(created_by=user)
            ).distinct()
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TaskCreateSerializer
        return TaskListSerializer
    
    def perform_create(self, serializer):
        # Only admins and managers can create tasks
        if not (self.request.user.is_admin or self.request.user.is_manager):
            raise PermissionDenied(
                "You don't have permission to create tasks"
            )
        serializer.save(created_by=self.request.user)


class TaskDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated, CanViewTask]
    
    def get_queryset(self):
        user = self.request.user
        queryset = Task.objects.select_related('assigned_to', 'created_by')
        
        if user.is_admin or user.is_manager:
            return queryset
        else:
            return queryset.filter(
                Q(assigned_to=user) | Q(created_by=user)
            ).distinct()
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return TaskUpdateSerializer
        return TaskSerializer
    
    def perform_update(self, serializer):
        user = self.request.user
        task = self.get_object()
        
        # Check permissions for updates
        if not (user.is_admin or user.is_manager):
            if task.assigned_to != user and task.created_by != user:
                raise PermissionDenied(
                    "You don't have permission to update this task"
                )
        
        serializer.save()
    
    def perform_destroy(self, instance):
        # Only admins can delete tasks
        if not self.request.user.is_admin:
            raise PermissionDenied(
                "Only admins can delete tasks"
            )
        instance.delete()


class TaskAssignView(generics.UpdateAPIView):
    serializer_class = TaskAssignSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrManager]
    
    def get_queryset(self):
        return Task.objects.all()
    
    def perform_update(self, serializer):
        serializer.save()
        return Response(
            {'message': 'Task assigned successfully'},
            status=status.HTTP_200_OK
        )


class MyTasksView(generics.ListAPIView):
    serializer_class = TaskListSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'priority']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'due_date', 'priority', 'status']
    ordering = ['-created_at']
    
    def get_queryset(self):
        return Task.objects.filter(
            assigned_to=self.request.user
        ).select_related('created_by')


class CreatedTasksView(generics.ListAPIView):
    serializer_class = TaskListSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrManager]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'priority', 'assigned_to']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'due_date', 'priority', 'status']
    ordering = ['-created_at']
    
    def get_queryset(self):
        return Task.objects.filter(
            created_by=self.request.user
        ).select_related('assigned_to')


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def update_task_status(request, pk):
    try:
        task = Task.objects.get(pk=pk)
        
        # Check if user can update this task
        if not (request.user.is_admin or 
                request.user.is_manager or 
                task.assigned_to == request.user):
            raise PermissionDenied(
                "You don't have permission to update this task"
            )
        
        new_status = request.data.get('status')
        if not new_status:
            return Response(
                {'error': 'Status is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate status transition
        serializer = TaskUpdateSerializer(task, data={'status': new_status}, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    except Task.DoesNotExist:
        return Response(
            {'error': 'Task not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def task_statistics(request):
    user = request.user
    queryset = Task.objects.all()
    
    if not (user.is_admin or user.is_manager):
        queryset = queryset.filter(
            Q(assigned_to=user) | Q(created_by=user)
        ).distinct()
    
    stats = {
        'total_tasks': queryset.count(),
        'todo_tasks': queryset.filter(status='TODO').count(),
        'in_progress_tasks': queryset.filter(status='IN_PROGRESS').count(),
        'completed_tasks': queryset.filter(status='COMPLETED').count(),
        'overdue_tasks': queryset.filter(
            due_date__lt=timezone.now(),
            status__in=['TODO', 'IN_PROGRESS']
        ).count(),
        'high_priority_tasks': queryset.filter(priority='HIGH').count(),
    }
    
    return Response(stats)
