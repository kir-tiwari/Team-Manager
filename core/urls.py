from django.urls import path
from . import views

urlpatterns = [
    path('', views.auth_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('signup/', views.auth_view, name='signup'),
    path('projects/', views.projects, name='projects'),
    path('projects/create/', views.create_project, name='create_project'),
    path('projects/<int:pk>/', views.project_detail, name='project_detail'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('projects/<int:pk>/task/create/', views.create_task, name='create_task'),
    path('team/', views.team, name='team'),
    path('tasks/<int:pk>/toggle/', views.toggle_task, name='toggle_task'),
    path('tasks/<int:pk>/delete/', views.delete_task, name='delete_task'),
    path('tasks/<int:pk>/update/', views.update_task, name='update_task'),
    path('tasks/<int:pk>/move/', views.move_task, name='move_task'), # For AJAX drag-drop
    path('task/create/', views.create_task, name='create_task'),
    path('invite/', views.invite_to_workspace, name='invite_to_workspace'),
    path('projects/<int:pk>/invite/', views.invite_member, name='invite_member'),
]
