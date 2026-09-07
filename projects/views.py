from django.shortcuts import render, get_object_or_404, redirect  # type: ignore[reportMissingImports]
from django.views.generic import CreateView  # type: ignore[reportMissingImports]
from django.contrib.auth.mixins import LoginRequiredMixin  # type: ignore[reportMissingImports]
from django.urls import reverse_lazy  # type: ignore[reportMissingImports]
from django.contrib import messages  # type: ignore[reportMissingImports]
from django.utils import timezone  # type: ignore[reportMissingImports]
from projects.models import Project, Task
from projects.forms import ProjectForm, TaskForm
from organizations.models import WorkspaceMember, Workspace  

def dashboard(request):
    active_workspace_id = request.session.get('active_workspace_id')
    
    # Get all workspaces the logged-in user belongs to
    user_workspaces = WorkspaceMember.objects.filter(user=request.user).select_related('workspace')

    # If no active workspace is set in the session, automatically default to their first available workspace
    if not active_workspace_id and user_workspaces.exists():
        active_workspace_id = user_workspaces.first().workspace.id
        request.session['active_workspace_id'] = active_workspace_id

    if active_workspace_id:
        projects = Project.objects.filter(workspace__id=active_workspace_id)
        members = WorkspaceMember.objects.filter(workspace__id=active_workspace_id).select_related('user')
    else:
        projects = Project.objects.none()
        members = WorkspaceMember.objects.none()

    return render(request, 'projects/dashboard.html', {
        'projects': projects,
        'members': members,
        'user_workspaces': user_workspaces,
        'active_workspace_id': active_workspace_id,
    })


def switch_workspace(request):
    if request.method == 'POST':
        workspace_id = request.POST.get('workspace_id')
        # Security check: Ensure the user actually belongs to the workspace they are trying to switch to
        if WorkspaceMember.objects.filter(user=request.user, workspace_id=workspace_id).exists():
            request.session['active_workspace_id'] = int(workspace_id)
            messages.success(request, "Active workspace switched successfully!")
        else:
            messages.error(request, "Invalid workspace selection.")
    return redirect('dashboard')


class ProjectCreateView(LoginRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/project_form.html'
    success_url = '/projects/dashboard/'

    def dispatch(self, request, *args, **kwargs):
        # Check if an active workspace is set in the session
        if not request.session.get('active_workspace_id'):
            messages.error(request, "Please select a workspace before creating a project.")
            return redirect('dashboard')
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        workspace_id = self.request.session.get('active_workspace_id')
        workspace = get_object_or_404(Workspace, id=workspace_id)
        form.instance.workspace = workspace
        return super().form_valid(form)


class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    success_url = reverse_lazy('dashboard')

    def form_valid(self, form):
        project = get_object_or_404(Project, id=self.kwargs['project_id'])
        form.instance.project = project
        
        response = super().form_valid(form)
        messages.success(self.request, f"Task '{form.instance.title}' added successfully!")
        return response


def toggle_task_status(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    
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