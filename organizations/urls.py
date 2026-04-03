from django.urls import path
from . import views

urlpatterns = [
    path('invite/', views.invite_member, name='invite_member'),
]
