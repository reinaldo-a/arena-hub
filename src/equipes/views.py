from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import ProtectedError
from django.shortcuts import redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import EquipeForm, JogadorForm
from .models import Equipe, Jogador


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


class JogadorListView(LoginRequiredMixin, ListView):
    model = Jogador
    paginate_by = 10

    def get_queryset(self):
        return super().get_queryset().select_related('equipe')


class JogadorDetailView(LoginRequiredMixin, DetailView):
    model = Jogador


class JogadorCreateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    model = Jogador
    form_class = JogadorForm
    permission_required = 'equipes.add_jogador'
    success_message = 'Jogador cadastrado com sucesso.'
    extra_context = {'titulo': 'Novo jogador'}

    def get_initial(self):
        initial = super().get_initial()
        equipe = self.request.GET.get('equipe')
        if equipe:
            initial['equipe'] = equipe
        return initial

    def get_success_url(self):
        return reverse('jogadores:detail', args=[self.object.pk])


class JogadorUpdateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Jogador
    form_class = JogadorForm
    permission_required = 'equipes.change_jogador'
    success_message = 'Jogador atualizado com sucesso.'
    extra_context = {'titulo': 'Editar jogador'}

    def get_success_url(self):
        return reverse('jogadores:detail', args=[self.object.pk])


class JogadorDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Jogador
    permission_required = 'equipes.delete_jogador'
    success_url = reverse_lazy('jogadores:list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Jogador excluído com sucesso.')
        return response
