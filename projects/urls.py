from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('create/', views.ProjectCreateView.as_view(), name='project_create'),
    path('<int:project_id>/tasks/create/', views.TaskCreateView.as_view(), name='task_create'),
    path('tasks/<int:task_id>/toggle/', views.toggle_task_status, name='toggle_task_status'),
    path('tasks/<int:task_id>/delete/', views.delete_task, name='task_delete'),
    path('<int:project_id>/delete/', views.delete_project, name='project_delete'),
]
