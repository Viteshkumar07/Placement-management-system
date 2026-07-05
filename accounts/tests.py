from rest_framework.test import APITestCase
from django.urls import reverse
from rest_framework import status
from .models import User, StudentProfile

class AuthenticationTests(APITestCase):

    def test_student_registration(self):
        url = reverse('register')
        data = {
            'username': 'teststudent',
            'email': 'student@test.com',
            'password': 'password123',
            'role': 'student'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(User.objects.get().role, 'student')
        self.assertTrue(StudentProfile.objects.filter(user__username='teststudent').exists())

    def test_login(self):
        # First register
        User.objects.create_user(username='testuser', password='password123', role='student')
        
        # Then login
        url = reverse('token_obtain_pair')
        data = {
            'username': 'testuser',
            'password': 'password123'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
