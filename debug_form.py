
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smashy_project.settings')
django.setup()

from users.forms import CustomUserCreationForm

def debug_form():
    print("Instantiating form...")
    data = {
        'email': 'bob_new@example.com',
        'password1': 'StrongPassword123!@#',
        'password2': 'StrongPassword123!@#'
    }
    try:
        form = CustomUserCreationForm(data=data)
        print("Form instantiated.")
        if form.is_valid():
            print("Form is valid.")
            form.save()
            print("User saved.")
        else:
            print(f"Form errors: {form.errors}")
    except Exception:
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    debug_form()
