# tasks/admin.py (REPLACE ALL CONTENT)

from django.contrib import admin
from .models import Task

# Register your models here.

# Option 1: Basic Registration
# admin.site.register(Task)

# Option 2: Enhanced Registration (Recommended for better visibility)
class TaskAdmin(admin.ModelAdmin):
    # What fields to display in the list view
    list_display = ('title', 'user', 'priority', 'complete', 'created', 'order')
    # Add a search bar for the title field
    search_fields = ('title',)
    # Add filters to quickly narrow down the list
    list_filter = ('complete', 'priority', 'created', 'user')
    # Make 'user' field read-only to prevent accidental assignment changes
    readonly_fields = ('user',) 

admin.site.register(Task, TaskAdmin)
