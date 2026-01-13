from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
from tasks.models import Task

User = get_user_model()


class AnalyticsTests(APITestCase):
    """Test analytics functionality"""
    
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
        
        # Create test tasks
        self.task1 = Task.objects.create(
            title='Task 1',
            description='Description 1',
            status='TODO',
            priority='HIGH',
            due_date=timezone.now() + timedelta(days=7),
            created_by=self.admin,
            assigned_to=self.regular_user
        )
        
        self.task2 = Task.objects.create(
            title='Task 2',
            description='Description 2',
            status='IN_PROGRESS',
            priority='MEDIUM',
            due_date=timezone.now() + timedelta(days=5),
            created_by=self.manager,
            assigned_to=self.regular_user
        )
        
        self.task3 = Task.objects.create(
            title='Task 3',
            description='Description 3',
            status='COMPLETED',
            priority='LOW',
            due_date=timezone.now() + timedelta(days=3),
            created_by=self.admin,
            assigned_to=self.manager
        )
    
    def get_auth_token(self, user):
        """Helper method to get authentication token"""
        response = self.client.post('/api/auth/login/', {
            'email': user.email,
            'password': 'testpass123'
        })
        return response.data['access']
    
    def test_admin_overview_analytics(self):
        """Test admin can view system-wide overview analytics"""
        token = self.get_auth_token(self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/analytics/overview/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.data
        self.assertIn('summary', data)
        self.assertIn('status_distribution', data)
        self.assertIn('priority_distribution', data)
        
        summary = data['summary']
        self.assertEqual(summary['total_tasks'], 3)
        self.assertEqual(summary['completed_tasks'], 1)
        self.assertEqual(summary['pending_tasks'], 2)
    
    def test_manager_overview_analytics(self):
        """Test manager can view team overview analytics"""
        token = self.get_auth_token(self.manager)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/analytics/overview/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.data
        self.assertIn('summary', data)
        self.assertIn('team_performance', data)
        
        # Manager should see tasks they created
        summary = data['summary']
        self.assertEqual(summary['total_tasks'], 1)  # Only task2 created by manager
    
    def test_user_overview_analytics(self):
        """Test user can view personal overview analytics"""
        token = self.get_auth_token(self.regular_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/analytics/overview/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.data
        self.assertIn('summary', data)
        self.assertIn('status_distribution', data)
        self.assertIn('priority_distribution', data)
        
        # User should see only tasks assigned to them
        summary = data['summary']
        self.assertEqual(summary['total_tasks'], 2)  # task1 and task2
    
    def test_admin_user_performance_analytics(self):
        """Test admin can view all user performance analytics"""
        token = self.get_auth_token(self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/analytics/user-performance/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.data
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 3)  # admin, manager, user
        
        # Check structure of performance data
        for user_data in data:
            self.assertIn('id', user_data)
            self.assertIn('username', user_data)
            self.assertIn('tasks_assigned', user_data)
            self.assertIn('tasks_completed', user_data)
    
    def test_manager_user_performance_analytics(self):
        """Test manager can view team user performance analytics"""
        token = self.get_auth_token(self.manager)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/analytics/user-performance/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.data
        self.assertIsInstance(data, list)
        # Manager should see users they manage
        self.assertGreaterEqual(len(data), 1)
    
    def test_user_personal_performance_analytics(self):
        """Test user can view personal performance analytics"""
        token = self.get_auth_token(self.regular_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/analytics/user-performance/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.data
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 1)  # Only personal data
        
        user_data = data[0]
        self.assertEqual(user_data['id'], self.regular_user.id)
        self.assertEqual(user_data['tasks_assigned'], 2)
        self.assertEqual(user_data['tasks_completed'], 0)
    
    def test_admin_task_distribution_analytics(self):
        """Test admin can view system-wide task distribution"""
        token = self.get_auth_token(self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/analytics/task-distribution/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.data
        self.assertIn('by_assignee', data)
        self.assertIn('by_creator', data)
        self.assertIn('status_timeline', data)
        
        # Check distribution data
        by_assignee = data['by_assignee']
        self.assertIsInstance(by_assignee, list)
        self.assertGreater(len(by_assignee), 0)
    
    def test_user_task_distribution_analytics(self):
        """Test user can view personal task distribution"""
        token = self.get_auth_token(self.regular_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/analytics/task-distribution/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.data
        self.assertIn('by_status', data)
        self.assertIn('by_priority', data)
        
        # Check personal distribution
        by_status = data['by_status']
        self.assertIsInstance(by_status, list)
        self.assertEqual(len(by_status), 2)  # TODO and IN_PROGRESS
    
    def test_overdue_tasks_analytics(self):
        """Test overdue tasks analytics"""
        # Create an overdue task
        overdue_task = Task.objects.create(
            title='Overdue Task',
            description='Overdue description',
            status='TODO',
            priority='HIGH',
            due_date=timezone.now() - timedelta(days=2),
            created_by=self.admin,
            assigned_to=self.regular_user
        )
        
        token = self.get_auth_token(self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/analytics/overdue-tasks/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.data
        self.assertIn('summary', data)
        self.assertIn('overdue_tasks', data)
        
        summary = data['summary']
        self.assertEqual(summary['total_overdue_tasks'], 1)
        self.assertEqual(summary['high_priority_overdue_tasks'], 1)
        
        overdue_tasks = data['overdue_tasks']
        self.assertIsInstance(overdue_tasks, list)
        self.assertEqual(len(overdue_tasks), 1)
        self.assertEqual(overdue_tasks[0]['id'], overdue_task.id)
    
    def test_productivity_metrics_admin(self):
        """Test productivity metrics for admin"""
        token = self.get_auth_token(self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/analytics/productivity-metrics/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.data
        self.assertIn('last_7_days', data)
        self.assertIn('last_30_days', data)
        self.assertIn('last_90_days', data)
        
        # Check metrics structure
        for period in ['last_7_days', 'last_30_days', 'last_90_days']:
            self.assertIn('tasks_created', data[period])
            self.assertIn('tasks_completed', data[period])
            self.assertIn('completion_rate', data[period])
            self.assertIn('avg_tasks_per_day', data[period])
    
    def test_productivity_metrics_manager(self):
        """Test productivity metrics for manager"""
        token = self.get_auth_token(self.manager)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/analytics/productivity-metrics/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.data
        self.assertIn('last_7_days', data)
        
        # Manager should see metrics for tasks they created
        self.assertEqual(data['last_30_days']['tasks_created'], 1)  # Only task2
    
    def test_productivity_metrics_user_forbidden(self):
        """Test regular user cannot access productivity metrics"""
        token = self.get_auth_token(self.regular_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/analytics/productivity-metrics/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_personal_analytics(self):
        """Test personal analytics endpoint"""
        token = self.get_auth_token(self.regular_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/analytics/personal/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.data
        self.assertIn('current_workload', data)
        self.assertIn('performance_metrics', data)
        self.assertIn('recent_activity', data)
        
        # Check workload data
        workload = data['current_workload']
        self.assertEqual(workload['total_assigned'], 2)
        self.assertEqual(workload['todo'], 1)
        self.assertEqual(workload['in_progress'], 1)
        self.assertEqual(workload['completed'], 0)
    
    def test_analytics_unauthorized(self):
        """Test analytics endpoints require authentication"""
        endpoints = [
            '/api/analytics/overview/',
            '/api/analytics/user-performance/',
            '/api/analytics/task-distribution/',
            '/api/analytics/overdue-tasks/',
            '/api/analytics/productivity-metrics/',
            '/api/analytics/personal/'
        ]
        
        for endpoint in endpoints:
            response = self.client.get(endpoint)
            self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_analytics_empty_data(self):
        """Test analytics with no tasks"""
        # Delete all tasks
        Task.objects.all().delete()
        
        token = self.get_auth_token(self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/analytics/overview/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.data
        self.assertEqual(data['summary']['total_tasks'], 0)
        self.assertEqual(data['summary']['completed_tasks'], 0)
        self.assertEqual(data['summary']['pending_tasks'], 0)
