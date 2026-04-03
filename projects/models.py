from django.db import models
from organizations.models import Workspace

class Project(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField()
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='projects')
    ai_score = models.IntegerField(null=True, blank=True)
    ai_feedback = models.TextField(blank=True)

    def __str__(self):
        return self.name

    @property
    def progress_percentage(self):
        total_tasks = self.tasks.count()
        if total_tasks == 0:
            return 0
        completed_tasks = self.tasks.filter(status='Done').count()
        return (completed_tasks / total_tasks) * 100

class Task(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('In-Progress', 'In-Progress'),
        ('Done', 'Done'),
    )

    title = models.CharField(max_length=255)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    due_date = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    reminder_sent_24h = models.BooleanField(default=False)
    reminder_sent_1h = models.BooleanField(default=False)

    def __str__(self):
        return self.title

    @property
    def time_late(self):
        from django.utils import timezone
        
        if not self.due_date:
            return None
        
        # If done, compare completed_at. Else, compare current time.
        end_time = self.completed_at if self.status == 'Done' and self.completed_at else timezone.now()
        
        if end_time > self.due_date:
            return end_time - self.due_date
        return None
        
    @property
    def time_late_display(self):
        delta = self.time_late
        if not delta:
            return ""
        days = delta.days
        hours, remainder = divmod(delta.seconds, 3600)
        minutes, _ = divmod(remainder, 60)
        
        parts = []
        if days > 0:
            parts.append(f"{days}d")
        if hours > 0:
            parts.append(f"{hours}h")
        if minutes > 0 or (days == 0 and hours == 0):
            parts.append(f"{minutes}m")
            
        return " ".join(parts) + " late"
