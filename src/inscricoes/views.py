from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import InscricaoForm
from .models import Inscricao


@login_required
def inscricao_list(request):
    inscricoes = Inscricao.objects.select_related('campeonato', 'equipe')
    page_obj = Paginator(inscricoes, 10).get_page(request.GET.get('page'))
    return render(request, 'inscricoes/inscricao_list.html', {
        'page_obj': page_obj,
        'paginator': page_obj.paginator,
        'is_paginated': page_obj.has_other_pages(),
        'object_list': page_obj.object_list,
    })


@login_required
def inscricao_detail(request, pk):
    inscricao = get_object_or_404(Inscricao.objects.select_related('campeonato', 'equipe'), pk=pk)
    return render(request, 'inscricoes/inscricao_detail.html', {'object': inscricao, 'inscricao': inscricao})


@login_required
@permission_required('inscricoes.add_inscricao', raise_exception=True)
@require_http_methods(['GET', 'POST'])
def inscricao_create(request):
    form = InscricaoForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        inscricao = form.save()
        messages.success(request, 'Inscrição cadastrada com sucesso.')
        return redirect('inscricoes:detail', pk=inscricao.pk)

    return render(request, 'inscricoes/inscricao_form.html', {'form': form, 'titulo': 'Nova inscrição'})


@login_required
@permission_required('inscricoes.change_inscricao', raise_exception=True)
@require_http_methods(['GET', 'POST'])
def inscricao_update(request, pk):
    inscricao = get_object_or_404(Inscricao, pk=pk)
    form = InscricaoForm(request.POST or None, instance=inscricao)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Inscrição atualizada com sucesso.')
        return redirect('inscricoes:detail', pk=inscricao.pk)

    return render(request, 'inscricoes/inscricao_form.html', {
        'form': form,
        'object': inscricao,
        'titulo': 'Editar inscrição',
    })


@login_required
@permission_required('inscricoes.delete_inscricao', raise_exception=True)
@require_http_methods(['GET', 'POST'])
def inscricao_delete(request, pk):
    inscricao = get_object_or_404(Inscricao, pk=pk)
    if request.method == 'POST':
        inscricao.delete()
        messages.success(request, 'Inscrição excluída com sucesso.')
        return redirect('inscricoes:list')

    return render(request, 'inscricoes/inscricao_confirm_delete.html', {'object': inscricao})
