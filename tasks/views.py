# tasks/views.py (REPLACE ALL CONTENT)

from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.views.generic.list import ListView
from django.views.generic.detail import DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView, FormView
from django.views import View # <-- Needed for TaskToggleComplete and TaskReorder
from django.http import HttpResponseRedirect, JsonResponse # <-- Needed for feature views
from django.contrib.auth.views import LoginView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login 
from django.db import transaction # <-- Needed for TaskReorder database safety
import json # <-- Needed for TaskReorder JSON parsing

from .models import Task


# ----------------------------------------------------------------------
# 1. Login View
# ----------------------------------------------------------------------
class CustomLoginView(LoginView):
    template_name = 'tasks/login.html'
    fields = '__all__' 
    redirect_authenticated_user = True 

    def get_success_url(self):
        return reverse_lazy('task_list')

# ----------------------------------------------------------------------
# 2. Registration View
# ----------------------------------------------------------------------
class RegisterPage(FormView):
    template_name = 'tasks/register.html'
    form_class = UserCreationForm
    success_url = reverse_lazy('task_list') 

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('task_list')
        return super(RegisterPage, self).dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        user = form.save()
        if user is not None:
            login(self.request, user)
        return super(RegisterPage, self).form_valid(form)


# ----------------------------------------------------------------------
# 3. Task List View (Read - List, Search, Filter, Sort, Reorder)
# ----------------------------------------------------------------------
class TaskList(LoginRequiredMixin, ListView): 
    model = Task
    context_object_name = 'tasks'
    template_name = 'tasks/task_list.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['count'] = context['tasks'].filter(complete=False).count()
        context['search_input'] = self.request.GET.get('search-area') or ''
        context['filter_complete'] = self.request.GET.get('filter-complete')
        context['sort_order'] = self.request.GET.get('sort') or 'custom_order' # Default to custom order
        return context

    def get_queryset(self):
        queryset = self.model.objects.filter(user=self.request.user)
        
        # --- Search Logic ---
        search_input = self.request.GET.get('search-area')
        if search_input:
            queryset = queryset.filter(title__icontains=search_input)
            
        # --- Filter Logic ---
        filter_complete = self.request.GET.get('filter-complete')
        if filter_complete == 'incomplete':
            queryset = queryset.filter(complete=False)
            
        # --- Sorting Logic ---
        sort_order = self.request.GET.get('sort')
        
        if sort_order == 'priority_desc':
            # Sort by Priority, High to Low
            return queryset.order_by('complete', '-priority', 'order') # Secondary sort by order
        elif sort_order == 'priority_asc':
            # Sort by Priority, Low to High
            return queryset.order_by('complete', 'priority', 'order') # Secondary sort by order
        else:
            # Default sorting: custom drag-and-drop order
            return queryset.order_by('complete', 'order') 


# ----------------------------------------------------------------------
# 4. Task Detail View (Read - Single Item)
# ----------------------------------------------------------------------
class TaskDetail(LoginRequiredMixin, DetailView):
    model = Task
    context_object_name = 'task' 
    template_name = 'tasks/task_detail.html'

    def get_queryset(self):
        return self.model.objects.filter(user=self.request.user)


# ----------------------------------------------------------------------
# 5. Task Create View (Create)
# ----------------------------------------------------------------------
class TaskCreate(LoginRequiredMixin, CreateView):
    model = Task
    fields = ['title', 'description', 'complete', 'priority'] 
    template_name = 'tasks/task_form.html' 
    success_url = reverse_lazy('task_list')

    # Assigns the task to the current logged-in user before saving
    def form_valid(self, form):
        form.instance.user = self.request.user
        # When creating a new task, set its 'order' to the highest existing order + 1,
        # ensuring it appears at the bottom of the list by default.
        max_order = Task.objects.filter(user=self.request.user).order_by('-order').first()
        form.instance.order = (max_order.order or 0) + 1 if max_order else 1
        return super(TaskCreate, self).form_valid(form)


# ----------------------------------------------------------------------
# 6. Task Update View (Update)
# ----------------------------------------------------------------------
class TaskUpdate(LoginRequiredMixin, UpdateView):
    model = Task
    fields = ['title', 'description', 'complete', 'priority'] 
    template_name = 'tasks/task_form.html' 
    success_url = reverse_lazy('task_list')

    def get_queryset(self):
        return self.model.objects.filter(user=self.request.user)


# ----------------------------------------------------------------------
# 7. Task Delete View (Delete)
# ----------------------------------------------------------------------
class TaskDelete(LoginRequiredMixin, DeleteView):
    model = Task
    context_object_name = 'task' 
    template_name = 'tasks/task_confirm_delete.html' 
    success_url = reverse_lazy('task_list')

    def get_queryset(self):
        return self.model.objects.filter(user=self.request.user)


# ----------------------------------------------------------------------
# 8. Task Toggle Complete View (UX Improvement)
# ----------------------------------------------------------------------
class TaskToggleComplete(LoginRequiredMixin, View):
    
    def post(self, request, pk, *args, **kwargs):
        task = get_object_or_404(Task, pk=pk, user=request.user)
        task.complete = not task.complete
        task.save()
        return HttpResponseRedirect(reverse('task_list'))


# ----------------------------------------------------------------------
# 9. Task Reorder View (Handles Drag and Drop)
# ----------------------------------------------------------------------
class TaskReorder(LoginRequiredMixin, View):
    model = Task # Define model for consistency

    def post(self, request, *args, **kwargs):
        # Only process if user is authenticated (LoginRequiredMixin handles main check)
        if not request.user.is_authenticated:
            return JsonResponse({'status': 'error', 'message': 'Authentication required'}, status=401)
            
        try:
            # Expects a JSON body with a list of task IDs in the new order
            data = json.loads(request.body)
            position_map = data.get('position', [])
            
            # Use a database transaction for safety
            with transaction.atomic():
                for index, task_id_str in enumerate(position_map):
                    # Convert ID to integer and set the new order
                    Task.objects.filter(user=request.user, id=int(task_id_str)).update(order=index + 1)
                    
            return JsonResponse({'status': 'success'}, status=200)

        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)
        except Exception as e:
            print(f"Error during task reorder: {e}")
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)