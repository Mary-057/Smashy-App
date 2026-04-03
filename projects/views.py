import json
import time
import requests
from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from .models import Project, Task
from .forms import ProjectForm, TaskForm
from organizations.models import WorkspaceMember

def dashboard(request):
    active_workspace_id = request.session.get('active_workspace_id')
    
    if active_workspace_id:
        projects = Project.objects.filter(workspace__id=active_workspace_id)
        members = WorkspaceMember.objects.filter(workspace__id=active_workspace_id).select_related('user')
    else:
        projects = Project.objects.none()
        members = WorkspaceMember.objects.none()

    return render(request, 'projects/dashboard.html', {
        'projects': projects,
        'members': members,
    })

class ProjectCreateView(LoginRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    success_url = reverse_lazy('dashboard')

    def form_valid(self, form):
        # 1. Get the Keycard (Active Workspace ID) from Session
        active_workspace_id = self.request.session.get('active_workspace_id')
        
        # 1.5. Fallback: If no keycard, try to find the user's default workspace
        if not active_workspace_id:
            first_membership = WorkspaceMember.objects.filter(user=self.request.user).first()
            if first_membership:
                active_workspace_id = first_membership.workspace.id
                self.request.session['active_workspace_id'] = active_workspace_id
            else:
                form.add_error(None, "You must belong to a workspace to create a project.")
                return self.form_invalid(form)

        # 2. Find the WorkspaceMember link (Verify the Keycard)
        member = get_object_or_404(
            WorkspaceMember, 
            user=self.request.user, 
            workspace__id=active_workspace_id
        )
        
        # 3. Attach the Workspace
        form.instance.workspace = member.workspace
        
        # 4. Save the project to the database
        response = super().form_valid(form)
        project = form.instance
        
        messages.success(self.request, f"Project '{project.name}' created successfully!")
        return response

class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    success_url = reverse_lazy('dashboard')

    def form_valid(self, form):
        # Attachment logic using URL kwarg
        project = get_object_or_404(Project, id=self.kwargs['project_id'])
        form.instance.project = project
        
        response = super().form_valid(form)
        messages.success(self.request, f"Task '{form.instance.title}' added successfully!")
        return response

def toggle_task_status(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    
    from django.utils import timezone
    # Simple toggle logic
    if task.status == 'Done':
        task.status = 'Pending'
        task.completed_at = None
    else:
        task.status = 'Done'
        task.completed_at = timezone.now()
        
    task.save()
    return redirect('dashboard')

def delete_project(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    if request.method == 'POST':
        project.delete()
        messages.success(request, f"Project '{project.name}' was deleted.")
    return redirect('dashboard')

def delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    if request.method == 'POST':
        task.delete()
        messages.success(request, f"Task '{task.title}' was deleted.")
    return redirect('dashboard')

