from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.shortcuts import get_object_or_404
from django.http import JsonResponse, HttpResponseForbidden
import json

def auth_view(request):
    context = {}

    if request.method == "POST":
        form_type = request.POST.get("form_type")

        # LOGIN
        if form_type == "login":
            username = request.POST.get("username")
            password = request.POST.get("password")

            user = authenticate(request, username=username, password=password)

            if user:
                login(request, user)
                return redirect('dashboard')
            else:
                context["login_error"] = "Invalid credentials"
                context["login_username"] = username

        # SIGNUP
        elif form_type == "signup":
            name = request.POST.get("full_name")
            username = request.POST.get("username")
            email = request.POST.get("email")
            password1 = request.POST.get("password1")
            password2 = request.POST.get("password2")

            if password1 != password2:
                context["signup_error"] = "Passwords do not match"
            elif User.objects.filter(username=username).exists():
                context["signup_error"] = "Username already exists"
            else:
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password1
                )
                user.first_name = name
                user.save()

                login(request, user)
                return redirect('dashboard')

            context["show_signup"] = True
            context["signup_name"] = name
            context["signup_username"] = username
            context["signup_email"] = email

    return render(request, "core/login.html", context)
def logout_view(request):
    logout(request)
    return redirect('login')

## project view

from django.contrib.auth.decorators import login_required
from .models import Project, Task

@login_required
def projects(request):
    projects = request.user.projects.all()

    return render(request, "core/projects.html", {
        "projects": projects,
        "active_count": projects.filter(status='active').count(),
    })


@login_required
def create_project(request):
    # if request.user.profile.role != 'admin':
    #     return HttpResponseForbidden("Only admins can create projects")

    if request.method == "POST":
        project = Project.objects.create(
            name=request.POST["name"],
            description=request.POST.get("description", ""),
            emoji=request.POST.get("emoji", "🗂"),
            owner=request.user
        )
        project.members.add(request.user)
        return redirect('projects')
## Project detail
@login_required
def project_detail(request, pk):
    project = Project.objects.get(pk=pk)

    tasks = project.tasks.all()

    tasks_by_status = {
        'todo': tasks.filter(status='todo'),
        'doing': tasks.filter(status='doing'),
        'done': tasks.filter(status='done'),
    }

    return render(request, "core/project_detail.html", {
        "project": project,
        "tasks_by_status": tasks_by_status,
        "total_tasks": tasks.count(),
        "todo_count": tasks.filter(status='todo').count(),
        "doing_count": tasks.filter(status='doing').count(),
        "done_count": tasks.filter(status='done').count(),
        "columns": [
            ('todo', 'To Do', '#6b6b80', 'background:rgba(107,107,128,.15);color:#6b6b80'),
            ('doing', 'In Progress', '#ffcc00', 'background:rgba(255,204,0,.15);color:#ffcc00'),
            ('done', 'Done', '#a8ff3e', 'background:rgba(168,255,62,.15);color:#a8ff3e'),
        ]
    })
## task crud
# @login_required
# @login_required
# def create_task(request, pk=None):
#     # Get project ID from URL or POST data
#     project_id = pk or request.POST.get('project')
#     project = Project.objects.get(pk=project_id)
#
#     if request.method == "POST":
#         Task.objects.create(
#             project=project,
#             name=request.POST["name"],
#             description=request.POST.get("description", ""),
#             assignee_id=request.POST.get("assignee") or request.user.id, # Uses the ID from select
#             priority=request.POST.get("priority", "medium"),
#             status=request.POST.get("status", "todo"),
#             due_date=request.POST.get("due_date") or None,
#         )
#     return redirect('project_detail', pk=project.id)
@login_required
def dashboard(request):
    my_tasks = Task.objects.filter(assignee=request.user)
    projects = request.user.projects.all()

    context = {
        "my_tasks": my_tasks,
        "my_task_count": my_tasks.count(),
        "total_projects": projects.count(),
        "active_projects": projects.filter(status='active').count(),
        "in_progress_count": Task.objects.filter(project__in=projects, status='doing').count(),
        "completed_count": Task.objects.filter(project__in=projects, status='done').count(),
        "overdue_count": sum(1 for t in my_tasks if t.is_overdue),
        "overdue_tasks": [t for t in my_tasks if t.is_overdue],
        "weekly_data": [0, 2, 4, 1, 5, 2, 0],
        "recent_projects": projects[:4],
        "all_projects": projects,
        "team_members": User.objects.all(),  # ✅ ADD THIS
    }

    return render(request, 'core/dashboard.html', context)
# @login_required
# def dashboard(request):
#     # Fetch tasks assigned specifically to the logged-in user
#     my_tasks = Task.objects.filter(assignee=request.user)[cite: 4, 8]
#     # Fetch projects where the user is a member
#     projects = request.user.projects.all()[cite: 4, 8]
#
#     context = {
#         "my_tasks": my_tasks,[cite: 8, 10]
#         "my_task_count": my_tasks.count(),[cite: 8, 10]
#         "total_projects": projects.count(),[cite: 8, 10]
#         "active_projects": projects.filter(status='active').count(),[cite: 8, 10]
#         "in_progress_count": Task.objects.filter(project__in=projects, status='doing').count(),[cite: 8, 10]
#         "completed_count": Task.objects.filter(project__in=projects, status='done').count(),[cite: 8, 10]
#         "overdue_count": sum(1 for t in my_tasks if t.is_overdue),[cite: 4, 10]
#         "overdue_tasks": [t for t in my_tasks if t.is_overdue],[cite: 10]
#         "weekly_data": [0, 2, 4, 1, 5, 2, 0],  # Example data for your JS chart
#         "recent_projects": projects[:4],[cite: 10]
#         "all_projects": projects,[cite: 10]
#     }
#     return render(request, 'core/dashboard.html', context)[cite: 8, 10]
def team(request):
    return render(request, 'core/team.html')
@login_required
def toggle_task(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if task.status == 'done':
        task.status = 'todo'
    else:
        task.status = 'done'
    task.save()
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))

# Required for the project_detail.html delete buttons
@login_required
def delete_task(request, pk):
    # if request.user.profile.role != 'admin':
    #     return HttpResponseForbidden("Only admins can delete task")
    task = get_object_or_404(Task, pk=pk)
    project_id = task.project.id
    task.delete()
    return redirect('project_detail', pk=project_id)

# Required for the Drag-and-Drop Kanban board

@login_required
def update_task(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.method == "POST":
        task.name = request.POST.get("name", task.name)
        task.status = request.POST.get("status", task.status)
        task.priority = request.POST.get("priority", task.priority)
        task.description = request.POST.get("description", task.description)
        due_date = request.POST.get("due_date")
        task.due_date = due_date if due_date else None
        task.save()
        return redirect('project_detail', pk=task.project.pk)
    return redirect('project_detail', pk=task.project.pk)

@login_required
def move_task(request, pk):
    """Handles the AJAX drag-and-drop status updates from the Kanban board"""
    if request.method == 'POST':
        task = get_object_or_404(Task, pk=pk)
        data = json.loads(request.body)
        task.status = data.get('status')
        task.save()
        return JsonResponse({'status': 'success'})
@login_required
@login_required
def create_task(request, pk=None):
    # if request.user.profile.role != 'admin':
    #     return HttpResponseForbidden("Only admins can update task")
    if request.method == "POST":
        project_id = pk or request.POST.get('project')

        if not project_id:
            return redirect('dashboard')  # fail safely

        project = get_object_or_404(Project, pk=project_id)

        Task.objects.create(
            project=project,
            name=request.POST.get("name"),
            description=request.POST.get("description", ""),
            assignee_id=request.POST.get("assignee") or request.user.id,
            priority=request.POST.get("priority", "medium"),
            status=request.POST.get("status", "todo"),
            due_date=request.POST.get("due_date") or None,
        )

        return redirect('project_detail', pk=project.id)

    return redirect('dashboard')
@login_required
def invite_to_workspace(request):
    if request.method == "POST":
        email = request.POST.get("email")
        role = request.POST.get("role")

        # simple placeholder logic
        print("Invite sent to:", email, "as", role)

        return redirect('dashboard')
@login_required
def invite_member(request, pk):
    project = get_object_or_404(Project, pk=pk)

    if request.method == "POST":
        identifier = request.POST.get("identifier")

        try:
            user = User.objects.get(username=identifier)
        except User.DoesNotExist:
            try:
                user = User.objects.get(email=identifier)
            except User.DoesNotExist:
                return redirect('project_detail', pk=pk)

        project.members.add(user)

    return redirect('project_detail', pk=pk)