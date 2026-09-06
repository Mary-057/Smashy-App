from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from projects.models import Project, Task
from organizations.models import Workspace, WorkspaceMember

User = get_user_model()

class ProjectAppTests(TestCase):
    def setUp(self):
        # 1. Create a test user (Change 'username' to 'email' if your CustomUser uses email login)
        self.user = User.objects.create_user(email='testuser@example.com', password='password123')
       
        
        # 2. Create a test workspace and link the user
        self.workspace = Workspace.objects.create(name="Test Workspace", slug="test-workspace")
        self.member = WorkspaceMember.objects.create(
            user=self.user,
            workspace=self.workspace,
            role='owner'
        )
        
        # 3. Create a dummy project inside the workspace
        self.project = Project.objects.create(
            name="Test Project",
            workspace=self.workspace
        )
        
        # 4. Log the user in and mimic the session 'active_workspace_id'
        self.client.login(email='testuser@example.com', password='password123')
        session = self.client.session
        session['active_workspace_id'] = self.workspace.id
        session.save()

    def test_dashboard_loads_correctly(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        # Verifies it passes the right project data to the template
        self.assertContains(response, "Test Project") 

    def test_project_deletion(self):
        response = self.client.post(reverse('delete_project', args=[self.project.id]))
        # 302 means a successful redirect back to the dashboard after deletion
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Project.objects.count(), 0)