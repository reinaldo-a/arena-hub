from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import EquipeForm, JogadorForm
from .models import Equipe, Jogador


def _paginar(request, queryset):
    page_obj = Paginator(queryset, 10).get_page(request.GET.get('page'))
    return {
        'page_obj': page_obj,
        'paginator': page_obj.paginator,
        'is_paginated': page_obj.has_other_pages(),
        'object_list': page_obj.object_list,
    }


@login_required
def equipe_list(request):
    return render(request, 'equipes/equipe_list.html', _paginar(request, Equipe.objects.all()))


@login_required
def equipe_detail(request, pk):
    equipe = get_object_or_404(Equipe, pk=pk)
    return render(request, 'equipes/equipe_detail.html', {'object': equipe, 'equipe': equipe})


@login_required
@permission_required('equipes.add_equipe', raise_exception=True)
@require_http_methods(['GET', 'POST'])
def equipe_create(request):
    form = EquipeForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        equipe = form.save()
        messages.success(request, 'Equipe cadastrada com sucesso.')
        return redirect('equipes:detail', pk=equipe.pk)

    return render(request, 'equipes/equipe_form.html', {'form': form, 'titulo': 'Nova equipe'})


@login_required
@permission_required('equipes.change_equipe', raise_exception=True)
@require_http_methods(['GET', 'POST'])
def equipe_update(request, pk):
    equipe = get_object_or_404(Equipe, pk=pk)
    form = EquipeForm(request.POST or None, request.FILES or None, instance=equipe)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Equipe atualizada com sucesso.')
        return redirect('equipes:detail', pk=equipe.pk)

    return render(request, 'equipes/equipe_form.html', {
        'form': form,
        'object': equipe,
        'titulo': 'Editar equipe',
    })


@login_required
@permission_required('equipes.delete_equipe', raise_exception=True)
@require_http_methods(['GET', 'POST'])
def equipe_delete(request, pk):
    equipe = get_object_or_404(Equipe, pk=pk)
    if request.method == 'POST':
        try:
            equipe.delete()
        except ProtectedError:
            messages.error(request, 'A equipe está vinculada a inscrições, jogadores ou partidas.')
            return redirect('equipes:detail', pk=equipe.pk)
        messages.success(request, 'Equipe excluída com sucesso.')
        return redirect('equipes:list')

    return render(request, 'equipes/equipe_confirm_delete.html', {'object': equipe})


@login_required
def jogador_list(request):
    jogadores = Jogador.objects.select_related('equipe')
    return render(request, 'equipes/jogador_list.html', _paginar(request, jogadores))


@login_required
def jogador_detail(request, pk):
    jogador = get_object_or_404(Jogador.objects.select_related('equipe'), pk=pk)
    return render(request, 'equipes/jogador_detail.html', {'object': jogador, 'jogador': jogador})


@login_required
@permission_required('equipes.add_jogador', raise_exception=True)
@require_http_methods(['GET', 'POST'])
def jogador_create(request):
    initial = {}
    if request.GET.get('equipe', '').isdigit():
        initial['equipe'] = request.GET['equipe']
    form = JogadorForm(request.POST or None, initial=initial)
    if request.method == 'POST' and form.is_valid():
        jogador = form.save()
        messages.success(request, 'Jogador cadastrado com sucesso.')
        return redirect('jogadores:detail', pk=jogador.pk)

    return render(request, 'equipes/jogador_form.html', {'form': form, 'titulo': 'Novo jogador'})


@login_required
@permission_required('equipes.change_jogador', raise_exception=True)
@require_http_methods(['GET', 'POST'])
def jogador_update(request, pk):
    jogador = get_object_or_404(Jogador, pk=pk)
    form = JogadorForm(request.POST or None, instance=jogador)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Jogador atualizado com sucesso.')
        return redirect('jogadores:detail', pk=jogador.pk)

    return render(request, 'equipes/jogador_form.html', {
        'form': form,
        'object': jogador,
        'titulo': 'Editar jogador',
    })


@login_required
@permission_required('equipes.delete_jogador', raise_exception=True)
@require_http_methods(['GET', 'POST'])
def jogador_delete(request, pk):
    jogador = get_object_or_404(Jogador, pk=pk)
    if request.method == 'POST':
        jogador.delete()
        messages.success(request, 'Jogador excluído com sucesso.')
        return redirect('jogadores:list')

    return render(request, 'equipes/jogador_confirm_delete.html', {'object': jogador})
