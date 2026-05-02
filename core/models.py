from django.db import models
from django.contrib.auth.models import User
from django.utils.timezone import now

class Profile(models.Model):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('member', 'Member'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='member')

    def __str__(self):
        return self.user.username


class Project(models.Model):
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('at_risk', 'At Risk'),
        ('done', 'Completed'),
    )

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    emoji = models.CharField(max_length=5, blank=True, default='🗂')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    due_date = models.DateField(null=True, blank=True)

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_projects')
    members = models.ManyToManyField(User, related_name='projects')

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def task_count(self):
        return self.tasks.count()

    @property
    def done_count(self):
        return self.tasks.filter(status='done').count()

    @property
    def open_count(self):
        return self.tasks.exclude(status='done').count()

    @property
    def progress(self):
        total = self.tasks.count()
        if total == 0:
            return 0
        return int((self.done_count / total) * 100)

    def __str__(self):
        return self.name


class Task(models.Model):
    STATUS_CHOICES = (
        ('todo', 'To Do'),
        ('doing', 'In Progress'),
        ('done', 'Done'),
    )

    PRIORITY_CHOICES = (
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    )

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    assignee = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='assigned_tasks')

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='todo')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    due_date = models.DateField(null=True, blank=True)
    progress = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_overdue(self):
        return self.due_date and self.due_date < now().date() and self.status != 'done'

    def __str__(self):
        return self.name
