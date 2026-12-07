from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import InscricaoForm
from .models import Inscricao


class InscricaoListView(LoginRequiredMixin, ListView):
    queryset = Inscricao.objects.select_related('campeonato', 'equipe')
    paginate_by = 10


class InscricaoDetailView(LoginRequiredMixin, DetailView):
    queryset = Inscricao.objects.select_related('campeonato', 'equipe')


class InscricaoCreateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    model = Inscricao
    form_class = InscricaoForm
    permission_required = 'inscricoes.add_inscricao'
    success_message = 'Inscrição cadastrada com sucesso.'
    extra_context = {'titulo': 'Nova inscrição'}

    def get_success_url(self):
        return reverse('inscricoes:detail', args=[self.object.pk])


class InscricaoUpdateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Inscricao
    form_class = InscricaoForm
    permission_required = 'inscricoes.change_inscricao'
    success_message = 'Inscrição atualizada com sucesso.'
    extra_context = {'titulo': 'Editar inscrição'}

    def get_success_url(self):
        return reverse('inscricoes:detail', args=[self.object.pk])


class InscricaoDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Inscricao
    permission_required = 'inscricoes.delete_inscricao'
    success_url = reverse_lazy('inscricoes:list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Inscrição excluída com sucesso.')
        return response
