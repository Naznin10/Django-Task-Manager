# tasks/urls.py (REPLACE ALL CONTENT)

from django.urls import path, reverse_lazy
# Import built-in Auth Views for security and simplicity
from django.contrib.auth.views import (
    LogoutView, 
    PasswordChangeView, 
    PasswordChangeDoneView
)
from django.views.generic import TemplateView # For a simple profile landing page

# Import ALL custom views
from .views import (
    TaskList, 
    RegisterPage, 
    TaskDetail, 
    TaskCreate, 
    TaskUpdate, 
    TaskDelete,
    CustomLoginView,    # <-- NEW
    TaskToggleComplete, # <-- NEW
    TaskReorder         # <-- NEW
)

urlpatterns = [
    # ----------------------------------
    # AUTHENTICATION PATHS
    # ----------------------------------
    # Login Path
    path('login/', CustomLoginView.as_view(), name='login'),
    
    # Logout Path (uses built-in view, redirects to login)
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),
    
    # Registration Path
    path('register/', RegisterPage.as_view(), name='register'),
    
    # Profile Landing Page
    path('profile/', TemplateView.as_view(template_name='tasks/profile.html'), name='profile'), 
    
    # Password Change View
    path('password-change/', 
         PasswordChangeView.as_view(
             template_name='tasks/password_change_form.html',
             success_url=reverse_lazy('password_change_done')
         ), 
         name='password_change'),
         
    # Password Change Confirmation View
    path('password-change/done/', 
         PasswordChangeDoneView.as_view(template_name='tasks/password_change_done.html'), 
         name='password_change_done'),
    
    # ----------------------------------
    # TASK CRUD & UX PATHS
    # ----------------------------------
    
    # R - Read (List) - Home Page
    path('', TaskList.as_view(), name='task_list'),
    
    # R - Read (Detail)
    path('task/<int:pk>/', TaskDetail.as_view(), name='task_detail'),
    
    # C - Create
    path('task-create/', TaskCreate.as_view(), name='task_create'),
    
    # U - Update
    path('task-update/<int:pk>/', TaskUpdate.as_view(), name='task_update'),
    
    # D - Delete
    path('task-delete/<int:pk>/', TaskDelete.as_view(), name='task_delete'),
    
    # UX Feature: Toggle Complete/Incomplete (POST only)
    path('task-toggle/<int:pk>/', TaskToggleComplete.as_view(), name='task_toggle'), # <-- NEW
    
    # UX Feature: Task Reorder (POST only, for Drag and Drop)
    path('task-reorder/', TaskReorder.as_view(), name='task_reorder'), # <-- NEW
]