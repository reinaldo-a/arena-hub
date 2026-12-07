from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import ProtectedError
from django.shortcuts import redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import EquipeForm
from .models import Equipe


class EquipeListView(LoginRequiredMixin, ListView):
    model = Equipe
    paginate_by = 10


class EquipeDetailView(LoginRequiredMixin, DetailView):
    model = Equipe


class EquipeCreateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    model = Equipe
    form_class = EquipeForm
    permission_required = 'equipes.add_equipe'
    success_message = 'Equipe cadastrada com sucesso.'
    extra_context = {'titulo': 'Nova equipe'}

    def get_success_url(self):
        return reverse('equipes:detail', args=[self.object.pk])


class EquipeUpdateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Equipe
    form_class = EquipeForm
    permission_required = 'equipes.change_equipe'
    success_message = 'Equipe atualizada com sucesso.'
    extra_context = {'titulo': 'Editar equipe'}

    def get_success_url(self):
        return reverse('equipes:detail', args=[self.object.pk])


class EquipeDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Equipe
    permission_required = 'equipes.delete_equipe'
    success_url = reverse_lazy('equipes:list')

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, 'A equipe está vinculada a inscrições, jogadores ou partidas.')
            return redirect('equipes:detail', pk=self.object.pk)
        messages.success(self.request, 'Equipe excluída com sucesso.')
        return response
