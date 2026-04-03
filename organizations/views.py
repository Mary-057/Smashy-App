from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from users.models import CustomUser
from .models import Workspace, WorkspaceMember

@login_required
def invite_member(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        workspace_id = request.session.get('active_workspace_id')
        
        if not workspace_id:
            messages.error(request, "No active workspace found.")
            return redirect('dashboard')
            
        workspace = get_object_or_404(Workspace, id=workspace_id)
        
        try:
            target_user = CustomUser.objects.get(email=email)
            
            # Check if they are already in the workspace
            if WorkspaceMember.objects.filter(workspace=workspace, user=target_user).exists():
                messages.info(request, f"{email} is already a member of this workspace.")
            else:
                # Add them directly
                WorkspaceMember.objects.create(
                    workspace=workspace,
                    user=target_user,
                    role='member'
                )
                messages.success(request, f"{email} has been successfully added to the workspace!")
                
        except CustomUser.DoesNotExist:
            messages.error(request, f"Could not find a user with the email {email}. They must register for Smashy first!")
            
    return redirect('dashboard')
