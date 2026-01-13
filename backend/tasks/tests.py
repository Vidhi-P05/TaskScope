from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
from tasks.models import Task

User = get_user_model()


class TaskTests(APITestCase):
    """Test task management functionality"""
    
    def setUp(self):
        """Set up test data"""
        self.admin = User.objects.create_user(
            email='admin@test.com',
            username='admin',
            password='testpass123',
            role='ADMIN'
        )
        
        self.manager = User.objects.create_user(
            email='manager@test.com',
            username='manager',
            password='testpass123',
            role='MANAGER'
        )
        
        self.regular_user = User.objects.create_user(
            email='user@test.com',
            username='user',
            password='testpass123',
            role='USER'
        )
        
        self.task_data = {
            'title': 'Test Task',
            'description': 'Test task description',
            'priority': 'HIGH',
            'due_date': (timezone.now() + timedelta(days=7)).isoformat(),
            'assigned_to': self.regular_user.id
        }
    
    def get_auth_token(self, user):
        """Helper method to get authentication token"""
        response = self.client.post('/api/auth/login/', {
            'email': user.email,
            'password': 'testpass123'
        })
        return response.data['access']
    
    def test_admin_can_create_task(self):
        """Test admin can create tasks"""
        token = self.get_auth_token(self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.post('/api/tasks/', self.task_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 1)
        
        task = Task.objects.first()
        self.assertEqual(task.title, 'Test Task')
        self.assertEqual(task.created_by, self.admin)
        self.assertEqual(task.assigned_to, self.regular_user)
    
    def test_manager_can_create_task(self):
        """Test manager can create tasks"""
        token = self.get_auth_token(self.manager)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.post('/api/tasks/', self.task_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 1)
        
        task = Task.objects.first()
        self.assertEqual(task.created_by, self.manager)
    
    def test_user_cannot_create_task(self):
        """Test regular user cannot create tasks"""
        token = self.get_auth_token(self.regular_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.post('/api/tasks/', self.task_data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Task.objects.count(), 0)
    
    def test_admin_can_list_all_tasks(self):
        """Test admin can list all tasks"""
        # Create tasks
        Task.objects.create(
            title='Task 1',
            description='Description 1',
            created_by=self.admin,
            assigned_to=self.regular_user
        )
        Task.objects.create(
            title='Task 2',
            description='Description 2',
            created_by=self.manager,
            assigned_to=self.manager
        )
        
        token = self.get_auth_token(self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/tasks/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)
    
    def test_user_can_only_view_assigned_tasks(self):
        """Test user can only view tasks assigned to them"""
        # Create tasks
        Task.objects.create(
            title='Task 1',
            description='Description 1',
            created_by=self.admin,
            assigned_to=self.regular_user
        )
        Task.objects.create(
            title='Task 2',
            description='Description 2',
            created_by=self.admin,
            assigned_to=self.manager
        )
        
        token = self.get_auth_token(self.regular_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/tasks/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['title'], 'Task 1')
    
    def test_task_filtering_by_status(self):
        """Test filtering tasks by status"""
        # Create tasks with different statuses
        Task.objects.create(
            title='TODO Task',
            description='Description 1',
            status='TODO',
            created_by=self.admin,
            assigned_to=self.regular_user
        )
        Task.objects.create(
            title='IN_PROGRESS Task',
            description='Description 2',
            status='IN_PROGRESS',
            created_by=self.admin,
            assigned_to=self.regular_user
        )
        
        token = self.get_auth_token(self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/tasks/?status=TODO')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['status'], 'TODO')
    
    def test_task_filtering_by_priority(self):
        """Test filtering tasks by priority"""
        # Create tasks with different priorities
        Task.objects.create(
            title='HIGH Priority Task',
            description='Description 1',
            priority='HIGH',
            created_by=self.admin,
            assigned_to=self.regular_user
        )
        Task.objects.create(
            title='LOW Priority Task',
            description='Description 2',
            priority='LOW',
            created_by=self.admin,
            assigned_to=self.regular_user
        )
        
        token = self.get_auth_token(self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/tasks/?priority=HIGH')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['priority'], 'HIGH')
    
    def test_task_search(self):
        """Test searching tasks by title and description"""
        Task.objects.create(
            title='Important Task',
            description='This is important',
            created_by=self.admin,
            assigned_to=self.regular_user
        )
        Task.objects.create(
            title='Regular Task',
            description='Regular description',
            created_by=self.admin,
            assigned_to=self.regular_user
        )
        
        token = self.get_auth_token(self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/tasks/?search=Important')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['title'], 'Important Task')
    
    def test_task_assignment(self):
        """Test task assignment functionality"""
        task = Task.objects.create(
            title='Test Task',
            description='Description',
            created_by=self.admin,
            assigned_to=None
        )
        
        token = self.get_auth_token(self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        data = {'assigned_to': self.regular_user.id}
        response = self.client.put(f'/api/tasks/{task.id}/assign/', data)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        task.refresh_from_db()
        self.assertEqual(task.assigned_to, self.regular_user)
    
    def test_user_cannot_assign_tasks(self):
        """Test regular user cannot assign tasks"""
        task = Task.objects.create(
            title='Test Task',
            description='Description',
            created_by=self.admin,
            assigned_to=None
        )
        
        token = self.get_auth_token(self.regular_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        data = {'assigned_to': self.regular_user.id}
        response = self.client.put(f'/api/tasks/{task.id}/assign/', data)
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_task_status_update(self):
        """Test task status update"""
        task = Task.objects.create(
            title='Test Task',
            description='Description',
            status='TODO',
            created_by=self.admin,
            assigned_to=self.regular_user
        )
        
        token = self.get_auth_token(self.regular_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        data = {'status': 'IN_PROGRESS'}
        response = self.client.post(f'/api/tasks/{task.id}/update-status/', data)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        task.refresh_from_db()
        self.assertEqual(task.status, 'IN_PROGRESS')
    
    def test_task_deletion_admin_only(self):
        """Test only admin can delete tasks"""
        task = Task.objects.create(
            title='Test Task',
            description='Description',
            created_by=self.admin,
            assigned_to=self.regular_user
        )
        
        # Test regular user cannot delete
        token = self.get_auth_token(self.regular_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        response = self.client.delete(f'/api/tasks/{task.id}/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        # Test admin can delete
        token = self.get_auth_token(self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        response = self.client.delete(f'/api/tasks/{task.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Task.objects.count(), 0)
    
    def test_task_validation_due_date_future(self):
        """Test validation for due date in future"""
        past_date = (timezone.now() - timedelta(days=1)).isoformat()
        task_data = self.task_data.copy()
        task_data['due_date'] = past_date
        
        token = self.get_auth_token(self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.post('/api/tasks/', task_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('due_date', response.data['details'])
    
    def test_task_statistics(self):
        """Test task statistics endpoint"""
        # Create tasks with different statuses
        Task.objects.create(
            title='TODO Task',
            description='Description 1',
            status='TODO',
            priority='HIGH',
            created_by=self.admin,
            assigned_to=self.regular_user
        )
        Task.objects.create(
            title='COMPLETED Task',
            description='Description 2',
            status='COMPLETED',
            priority='MEDIUM',
            created_by=self.admin,
            assigned_to=self.regular_user
        )
        
        token = self.get_auth_token(self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/tasks/statistics/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        stats = response.data
        self.assertEqual(stats['total_tasks'], 2)
        self.assertEqual(stats['todo_tasks'], 1)
        self.assertEqual(stats['completed_tasks'], 1)
        self.assertEqual(stats['high_priority_tasks'], 1)
