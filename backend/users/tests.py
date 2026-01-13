from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


class UserRegistrationTests(APITestCase):
    """Test user registration functionality"""
    
    def test_user_registration_success(self):
        """Test successful user registration"""
        data = {
            'email': 'newuser@test.com',
            'username': 'newuser',
            'password': 'SecurePass123',
            'password_confirm': 'SecurePass123',
            'first_name': 'New',
            'last_name': 'User',
            'role': 'USER'
        }
        
        response = self.client.post('/api/auth/register/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)
        
        user = User.objects.get(email='newuser@test.com')
        self.assertEqual(user.username, 'newuser')
        self.assertEqual(user.role, 'USER')
        self.assertTrue(user.check_password('SecurePass123'))
    
    def test_user_registration_password_mismatch(self):
        """Test registration with password mismatch"""
        data = {
            'email': 'newuser@test.com',
            'username': 'newuser',
            'password': 'SecurePass123',
            'password_confirm': 'DifferentPass123',
            'first_name': 'New',
            'last_name': 'User',
            'role': 'USER'
        }
        
        response = self.client.post('/api/auth/register/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(User.objects.count(), 0)
    
    def test_user_registration_duplicate_email(self):
        """Test registration with duplicate email"""
        User.objects.create_user(
            email='existing@test.com',
            username='existing',
            password='testpass123'
        )
        
        data = {
            'email': 'existing@test.com',
            'username': 'newuser',
            'password': 'SecurePass123',
            'password_confirm': 'SecurePass123',
            'first_name': 'New',
            'last_name': 'User',
            'role': 'USER'
        }
        
        response = self.client.post('/api/auth/register/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_user_registration_invalid_role(self):
        """Test registration with invalid role"""
        data = {
            'email': 'newuser@test.com',
            'username': 'newuser',
            'password': 'SecurePass123',
            'password_confirm': 'SecurePass123',
            'first_name': 'New',
            'last_name': 'User',
            'role': 'INVALID_ROLE'
        }
        
        response = self.client.post('/api/auth/register/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class UserAuthenticationTests(APITestCase):
    """Test user authentication functionality"""
    
    def setUp(self):
        """Set up test user"""
        self.user = User.objects.create_user(
            email='test@test.com',
            username='testuser',
            password='testpass123',
            role='USER'
        )
    
    def test_login_success(self):
        """Test successful login"""
        data = {
            'email': 'test@test.com',
            'password': 'testpass123'
        }
        
        response = self.client.post('/api/auth/login/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertEqual(response.data['user']['email'], 'test@test.com')
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        data = {
            'email': 'test@test.com',
            'password': 'wrongpassword'
        }
        
        response = self.client.post('/api/auth/login/', data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_login_nonexistent_user(self):
        """Test login with nonexistent user"""
        data = {
            'email': 'nonexistent@test.com',
            'password': 'testpass123'
        }
        
        response = self.client.post('/api/auth/login/', data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_logout_success(self):
        """Test successful logout"""
        # First login to get token
        login_response = self.client.post('/api/auth/login/', {
            'email': 'test@test.com',
            'password': 'testpass123'
        })
        token = login_response.data['access']
        
        # Then logout
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        response = self.client.post('/api/auth/logout/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_logout_without_token(self):
        """Test logout without authentication token"""
        response = self.client.post('/api/auth/logout/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class UserProfileTests(APITestCase):
    """Test user profile functionality"""
    
    def setUp(self):
        """Set up test user"""
        self.user = User.objects.create_user(
            email='test@test.com',
            username='testuser',
            password='testpass123',
            role='USER',
            first_name='Test',
            last_name='User'
        )
        self.token = self.get_auth_token()
    
    def get_auth_token(self):
        """Helper method to get authentication token"""
        response = self.client.post('/api/auth/login/', {
            'email': 'test@test.com',
            'password': 'testpass123'
        })
        return response.data['access']
    
    def test_get_profile_success(self):
        """Test getting user profile"""
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
        response = self.client.get('/api/auth/profile/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], 'test@test.com')
        self.assertEqual(response.data['username'], 'testuser')
        self.assertEqual(response.data['role'], 'USER')
    
    def test_update_profile_success(self):
        """Test updating user profile"""
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
        data = {
            'first_name': 'Updated',
            'last_name': 'Name'
        }
        
        response = self.client.put('/api/auth/profile/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Updated')
        self.assertEqual(self.user.last_name, 'Name')
    
    def test_update_profile_without_auth(self):
        """Test updating profile without authentication"""
        data = {
            'first_name': 'Updated',
            'last_name': 'Name'
        }
        
        response = self.client.put('/api/auth/profile/', data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class UserManagementTests(APITestCase):
    """Test user management functionality (Admin/Manager only)"""
    
    def setUp(self):
        """Set up test users"""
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
    
    def test_admin_can_list_users(self):
        """Test admin can list all users"""
        token = self.get_auth_token(self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/auth/users/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 3)
    
    def test_manager_can_list_users(self):
        """Test manager can list all users"""
        token = self.get_auth_token(self.manager)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/auth/users/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 3)
    
    def test_user_cannot_list_users(self):
        """Test regular user cannot list users"""
        token = self.get_auth_token(self.regular_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = self.client.get('/api/auth/users/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_admin_can_update_user(self):
        """Test admin can update user"""
        token = self.get_auth_token(self.admin)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        data = {'first_name': 'Updated by Admin'}
        response = self.client.put(f'/api/auth/users/{self.regular_user.id}/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_manager_can_update_user(self):
        """Test manager can update user"""
        token = self.get_auth_token(self.manager)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        data = {'first_name': 'Updated by Manager'}
        response = self.client.put(f'/api/auth/users/{self.regular_user.id}/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_user_cannot_update_other_user(self):
        """Test regular user cannot update other user"""
        token = self.get_auth_token(self.regular_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        data = {'first_name': 'Should not work'}
        response = self.client.put(f'/api/auth/users/{self.manager.id}/', data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def get_auth_token(self, user):
        """Helper method to get authentication token"""
        response = self.client.post('/api/auth/login/', {
            'email': user.email,
            'password': 'testpass123'
        })
        return response.data['access']
