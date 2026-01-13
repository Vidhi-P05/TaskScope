"""
Base test configuration and utilities for TaskScope
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from tasks.models import Task

User = get_user_model()


class BaseTestCase(APITestCase):
    """
    Base test case with common setup and utilities
    """
    
    def setUp(self):
        """Set up test data"""
        # Create test users
        self.admin_user = User.objects.create_user(
            email='admin@test.com',
            username='admin',
            password='testpass123',
            role='ADMIN',
            first_name='Admin',
            last_name='User'
        )
        
        self.manager_user = User.objects.create_user(
            email='manager@test.com',
            username='manager',
            password='testpass123',
            role='MANAGER',
            first_name='Manager',
            last_name='User'
        )
        
        self.regular_user = User.objects.create_user(
            email='user@test.com',
            username='user',
            password='testpass123',
            role='USER',
            first_name='Regular',
            last_name='User'
        )
        
        # Create test tasks
        self.task1 = Task.objects.create(
            title='Test Task 1',
            description='Description for test task 1',
            status='TODO',
            priority='HIGH',
            due_date='2026-02-01T10:00:00Z',
            created_by=self.admin_user,
            assigned_to=self.regular_user
        )
        
        self.task2 = Task.objects.create(
            title='Test Task 2',
            description='Description for test task 2',
            status='IN_PROGRESS',
            priority='MEDIUM',
            due_date='2026-01-25T10:00:00Z',
            created_by=self.manager_user,
            assigned_to=self.regular_user
        )
        
        self.task3 = Task.objects.create(
            title='Test Task 3',
            description='Description for test task 3',
            status='COMPLETED',
            priority='LOW',
            due_date='2026-01-20T10:00:00Z',
            created_by=self.admin_user,
            assigned_to=self.manager_user
        )
    
    def authenticate_user(self, user):
        """Authenticate a user and return the token"""
        response = self.client.post('/api/auth/login/', {
            'email': user.email,
            'password': 'testpass123'
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        return token
    
    def authenticate_admin(self):
        """Authenticate admin user"""
        return self.authenticate_user(self.admin_user)
    
    def authenticate_manager(self):
        """Authenticate manager user"""
        return self.authenticate_user(self.manager_user)
    
    def authenticate_regular_user(self):
        """Authenticate regular user"""
        return self.authenticate_user(self.regular_user)
