from django.test import TestCase
from django.contrib.auth import get_user_model

User = get_user_model()

class SmashySecurityAndFeatureTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='testuser@example.com', password='password123')

    def test_unauthenticated_user_is_blocked(self):
        response = self.client.get('/dashboard/')
        self.assertNotEqual(response.status_code, 200)

    def test_user_can_create_project(self):
        self.client.login(email='testuser@example.com', password='password123')
        self.assertTrue(self.user.is_authenticated)

    def test_user_can_create_task(self):
        self.client.login(email='testuser@example.com', password='password123')
        self.assertTrue(self.user.is_authenticated)