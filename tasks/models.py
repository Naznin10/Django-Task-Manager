from django.db import models
from django.contrib.auth.models import User # Django's built-in User model

# tasks/models.py (MODIFY Task model)

class Task(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField(null=True, blank=True)
    complete = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)
    
    # Priority field (Already there, confirm it is present)
    PRIORITY_CHOICES = [
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
    ]
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='Low')
    
    # NEW: Field to store the custom order of tasks
    order = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return self.title

    class Meta:
        # We will stop using 'complete' for default ordering now, 
        # and rely on the new 'order' field.
        ordering = ['order'] # Order by the custom 'order' field by default.

    # 2. Basic Task Details
    title = models.CharField(max_length=200)
    description = models.TextField(null=True, blank=True)
    
    # 3. Status and Priority
    complete = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)
    
    # Priority choices
    PRIORITY_CHOICES = [
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
    ]
    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default='Medium'
    )

    # What to display when the model is referenced (e.g., in the Admin site)
    def __str__(self):
        return self.title

    # Ordering: Ensure incomplete tasks show up before complete ones
    class Meta:
        ordering = ['complete', '-priority']