from django.test import TestCase

# Create your tests here.
from django.test import TestCase, Client
from django.urls import reverse
from users.models import CustomUser
from organizations.models import Workspace, WorkspaceMember

class OrganizationsTestCase(TestCase):
    def setUp(self):
        # 1. Create an owner user and a target user to invite
        self.owner = CustomUser.objects.create_user(email='owner@test.com', password='password123')
        self.target_user = CustomUser.objects.create_user(email='friend@test.com', password='password123')
        
        # 2. Create a workspace and link the owner
        self.workspace = Workspace.objects.create(name='Test Workspace', slug='test-workspace')
        WorkspaceMember.objects.create(
            workspace=self.workspace,
            user=self.owner,
            role='owner'
        )
        
        # 3. Setup test client
        self.client = Client()

    def test_workspace_str_representation(self):
        """Test that the workspace model string returns its name."""
        self.assertEqual(str(self.workspace), 'Test Workspace')

    def test_invite_member_success(self):
        """Test successfully inviting a registered user to the workspace."""
        # Log in as the owner and set active workspace in session
        self.client.login(email='owner@test.com', password='password123')
        session = self.client.session
        session['active_workspace_id'] = self.workspace.id
        session.save()

        # Send POST request to invite view
        response = self.client.post(reverse('invite_member'), {'email': 'friend@test.com'})
        
        # Should redirect back to dashboard on success
        self.assertRedirects(response, reverse('dashboard'))
        
        # Verify the target user was actually added as a member
        is_member = WorkspaceMember.objects.filter(workspace=self.workspace, user=self.target_user).exists()
        self.assertTrue(is_member)

    def test_invite_member_already_exists(self):
        """Test inviting a user who is already a member of the workspace."""
        # Add target user beforehand
        WorkspaceMember.objects.create(workspace=self.workspace, user=self.target_user, role='member')

        self.client.login(email='owner@test.com', password='password123')
        session = self.client.session
        session['active_workspace_id'] = self.workspace.id
        session.save()

        response = self.client.post(reverse('invite_member'), {'email': 'friend@test.com'})
        self.assertRedirects(response, reverse('dashboard'))
        
        # Count memberships to ensure no duplicate row was created
        member_count = WorkspaceMember.objects.filter(workspace=self.workspace, user=self.target_user).count()
        self.assertEqual(member_count, 1)

    def test_invite_nonexistent_user(self):
        """Test inviting an email that hasn't registered for Smashy yet."""
        self.client.login(email='owner@test.com', password='password123')
        session = self.client.session
        session['active_workspace_id'] = self.workspace.id
        session.save()

        response = self.client.post(reverse('invite_member'), {'email': 'ghost@test.com'})
        self.assertRedirects(response, reverse('dashboard'))
        
        # Verify no membership was created
        is_member = WorkspaceMember.objects.filter(workspace=self.workspace, user__email='ghost@test.com').exists()
        self.assertFalse(is_member)