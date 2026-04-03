
import os
import django
import traceback

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smashy_project.settings')
django.setup()

from django.test import Client
from users.models import CustomUser
from organizations.models import Workspace

def run_verification():
    print("Setting up signup verification...")
    
    email = "alice_final@example.com"
    password = "StrongPassword123!@#"
    
    # Clean
    CustomUser.objects.filter(email=email).delete()
    
    client = Client()
    print(f"Posting signup for {email}...")
    
    response = client.post('/users/signup/', {
        'email': email,
        'pass1': password, # Wait, UserCreationForm default fields are 'password1' not 'pass1'? Checks UserCreationForm source... NO! It IS 'password1' and 'password2' usually.
        # Let's double check Standard Django UserCreationForm fields.
        # It defines: password1 = ... password2 = ...
        # So inputs are 'password1', 'password2'.
        'password1': password,
        'password2': password
    })
    
    # Check redirect
    if response.status_code == 302:
        print(f"SUCCESS: Redirected to {response.url}")
        
        # Verify DB
        user = CustomUser.objects.get(email=email)
        print(f"SUCCESS: User {user.email} created.")
        
        # Verify Session
        session = client.session
        active_ws_id = session.get('active_workspace_id')
        if active_ws_id:
             print(f"SUCCESS: Session active_workspace_id is {active_ws_id}")
             # Check workspace
             ws = Workspace.objects.get(id=active_ws_id)
             if ws.members.filter(id=user.id).exists():
                 print(f"SUCCESS: User linked to {ws.name}")
             else:
                 print("FAILURE: User not linked to workspace.")
        else:
             print("FAILURE: Session not set.")
             
    else:
        print(f"FAILURE: Status {response.status_code}")
        if response.context and 'form' in response.context:
            for field, errors in response.context['form'].errors.items():
                print(f"Field '{field}': {errors}")
        else:
            print("No form errors found in context. Printing content snippet:")
            print(response.content.decode('utf-8')[:1000])

if __name__ == '__main__':
    run_verification()
