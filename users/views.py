from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.utils.text import slugify
from .models import CustomUser
from .forms import CustomUserCreationForm
from organizations.models import Workspace, WorkspaceMember

def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            
            workspace_name = f"{user.email.split('@')[0]}'s Workspace"
            base_slug = slugify(workspace_name)
            slug = base_slug
            counter = 1
            while Workspace.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            
            workspace = Workspace.objects.create(name=workspace_name, slug=slug)
            WorkspaceMember.objects.create(
                user=user,
                workspace=workspace,
                role='owner'
            )
            request.session['active_workspace_id'] = workspace.id
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'signup.html', {'form': form})