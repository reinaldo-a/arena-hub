from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Exists, OuterRef, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.timezone import localdate
from django.views.decorators.http import require_http_methods

from equipes.models import Equipe
from inscricoes.forms import InscricaoGrupoForm
from inscricoes.models import Inscricao, InscricaoIndividual
from modalidades.models import Modalidade

from .forms import CampeonatoForm, PartidaForm
from .models import Campeonato, Partida


@login_required
def campeonato_list(request):
    busca = request.GET.get('q', '').strip()
    modalidade_id = request.GET.get('modalidade', '')

    campeonatos = Campeonato.objects.select_related('modalidade').annotate(
        inscrito=Exists(Inscricao.objects.filter(campeonato=OuterRef('pk'), responsavel=request.user))
        | Exists(InscricaoIndividual.objects.filter(campeonato=OuterRef('pk'), jogador=request.user)),
    )
    if busca:
        campeonatos = campeonatos.filter(nome__icontains=busca)
    if modalidade_id.isdigit():
        campeonatos = campeonatos.filter(modalidade_id=modalidade_id)

    page_obj = Paginator(campeonatos, 10).get_page(request.GET.get('page'))
    return render(request, 'campeonatos/campeonato_list.html', {
        'page_obj': page_obj,
        'busca': busca,
        'modalidade_id': modalidade_id,
        'modalidades': Modalidade.objects.all(),
        'hoje': localdate(),
    })


@login_required
@require_http_methods(['GET', 'HEAD'])
def campeonato_detail(request, pk):
    campeonato = get_object_or_404(Campeonato, pk=pk)
    return render_campeonato(request, campeonato)


def render_campeonato(request, campeonato, form=None, status=200):
    abertas = campeonato.data_fim >= localdate()
    context = {
        'campeonato': campeonato,
        'inscricoes_abertas': abertas,
        'partidas': campeonato.partidas.select_related(
            'equipe_casa', 'equipe_visitante', 'jogador_casa', 'jogador_visitante',
        ),
    }
    if campeonato.individual:
        inscritos = campeonato.inscricoes_individuais.select_related('jogador')
        context.update(inscritos=inscritos, minha_inscricao=inscritos.filter(jogador=request.user).first())
    else:
        minha_inscricao = campeonato.inscricoes.filter(responsavel=request.user).first()
        context.update(
            inscritos=campeonato.inscricoes.select_related('equipe').prefetch_related('equipe__jogadores'),
            minha_inscricao=minha_inscricao,
        )
        if abertas:
            context['form_inscricao'] = form if form is not None else InscricaoGrupoForm(inscricao=minha_inscricao)
    return render(request, 'campeonatos/campeonato_detail.html', context, status=status)


@login_required
@require_http_methods(['POST'])
@transaction.atomic
def campeonato_inscrever(request, pk):
    campeonato = get_object_or_404(Campeonato.objects.select_for_update(), pk=pk)
    if campeonato.data_fim < localdate():
        messages.error(request, 'As inscrições para este campeonato estão encerradas.')
        return redirect('campeonatos:detail', pk=pk)

    if campeonato.individual:
        campeonato.inscricoes_individuais.get_or_create(jogador=request.user)
        messages.success(request, 'Você está inscrito no campeonato.')
    else:
        inscricao = campeonato.inscricoes.select_related('equipe').filter(responsavel=request.user).first()
        form = InscricaoGrupoForm(request.POST, inscricao=inscricao)
        if not form.is_valid():
            return render_campeonato(request, campeonato, form=form, status=400)

        if inscricao:
            equipe = inscricao.equipe
            messages.success(request, 'Lista de jogadores atualizada.')
        else:
            equipe = Equipe.objects.create(nome=form.cleaned_data['grupo'])
            campeonato.inscricoes.create(equipe=equipe, responsavel=request.user)
            messages.success(request, 'Grupo inscrito no campeonato.')
        for nome in form.cleaned_data['jogadores']:
            equipe.jogadores.get_or_create(nome=nome)
    return redirect('campeonatos:detail', pk=pk)


@login_required
@require_http_methods(['GET', 'POST'])
def campeonato_create(request):
    form = CampeonatoForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        campeonato = form.save(commit=False)
        campeonato.organizador = request.user
        campeonato.save()
        messages.success(request, f'Campeonato "{campeonato}" cadastrado com sucesso.')
        return redirect('campeonatos:detail', pk=campeonato.pk)

    return render(request, 'campeonatos/campeonato_form.html', {
        'form': form,
        'titulo': 'Novo campeonato',
    })


@login_required
@require_http_methods(['GET', 'POST'])
@transaction.atomic
def campeonato_update(request, pk):
    campeonatos = Campeonato.objects.select_for_update() if request.method == 'POST' else Campeonato.objects.all()
    campeonato = get_object_or_404(campeonatos, pk=pk)
    if campeonato.organizador_id != request.user.pk and not request.user.has_perm('campeonatos.change_campeonato'):
        raise PermissionDenied
    form = CampeonatoForm(request.POST or None, instance=campeonato)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'Campeonato "{campeonato}" atualizado com sucesso.')
        return redirect('campeonatos:detail', pk=campeonato.pk)

    return render(request, 'campeonatos/campeonato_form.html', {
        'form': form,
        'campeonato': campeonato,
        'titulo': 'Editar campeonato',
    })


@login_required
@require_http_methods(['GET', 'POST'])
def campeonato_delete(request, pk):
    campeonato = get_object_or_404(Campeonato, pk=pk)
    if campeonato.organizador_id != request.user.pk and not request.user.has_perm('campeonatos.delete_campeonato'):
        raise PermissionDenied
    if request.method == 'POST':
        nome = str(campeonato)
        campeonato.delete()
        messages.success(request, f'Campeonato "{nome}" excluído com sucesso.')
        return redirect('campeonatos:list')

    return render(request, 'campeonatos/campeonato_confirm_delete.html', {'campeonato': campeonato})


@login_required
def partida_list(request):
    campeonato_id = request.GET.get('campeonato', '')

    grupos_do_usuario = Inscricao.objects.filter(campeonato=OuterRef('campeonato_id'), responsavel=request.user)
    historico = Partida.objects.filter(
        Q(jogador_casa=request.user) | Q(jogador_visitante=request.user)
        | Exists(grupos_do_usuario.filter(equipe=OuterRef('equipe_casa_id')))
        | Exists(grupos_do_usuario.filter(equipe=OuterRef('equipe_visitante_id'))),
    )
    partidas = historico.select_related(
        'campeonato', 'equipe_casa', 'equipe_visitante', 'jogador_casa', 'jogador_visitante',
    ).order_by('-pk')
    if campeonato_id.isdigit():
        partidas = partidas.filter(campeonato_id=campeonato_id)

    page_obj = Paginator(partidas, 10).get_page(request.GET.get('page'))
    return render(request, 'campeonatos/partida_list.html', {
        'page_obj': page_obj,
        'campeonato_id': campeonato_id,
        'campeonatos': Campeonato.objects.filter(pk__in=historico.values('campeonato_id')),
    })


@login_required
def partida_detail(request, pk):
    partida = get_object_or_404(
        Partida.objects.select_related(
            'campeonato', 'equipe_casa', 'equipe_visitante', 'jogador_casa', 'jogador_visitante',
        ), pk=pk,
    )
    return render(request, 'campeonatos/partida_detail.html', {'partida': partida})


@login_required
@require_http_methods(['GET', 'POST'])
def partida_create(request):
    campeonatos = Campeonato.objects.all()
    campeonato = None
    campeonato_id = request.GET.get('campeonato', '')
    if campeonato_id.isdigit():
        campeonato = get_object_or_404(campeonatos, pk=campeonato_id)
    if not request.user.has_perm('campeonatos.add_partida'):
        if campeonato is None or campeonato.organizador_id != request.user.pk:
            raise PermissionDenied
        campeonatos = campeonatos.filter(pk=campeonato.pk)
    form = PartidaForm(request.POST or None, campeonatos=campeonatos, campeonato=campeonato)
    if request.method == 'POST' and form.is_valid():
        partida = form.save()
        messages.success(request, f'Partida "{partida.mandante} x {partida.visitante}" cadastrada com sucesso.')
        return redirect('partidas:detail', pk=partida.pk)

    return render(request, 'campeonatos/partida_form.html', {
        'form': form,
        'campeonato': campeonato,
        'titulo': 'Nova partida',
    })


@login_required
@require_http_methods(['GET', 'POST'])
def partida_update(request, pk):
    partida = get_object_or_404(Partida.objects.select_related('campeonato'), pk=pk)
    campeonato = partida.campeonato
    if campeonato.organizador_id != request.user.pk and not request.user.has_perm('campeonatos.change_partida'):
        raise PermissionDenied
    form = PartidaForm(
        request.POST or None, instance=partida,
        campeonatos=Campeonato.objects.filter(pk=campeonato.pk), campeonato=campeonato,
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'Partida "{partida.mandante} x {partida.visitante}" atualizada com sucesso.')
        return redirect('partidas:detail', pk=partida.pk)

    return render(request, 'campeonatos/partida_form.html', {
        'form': form,
        'partida': partida,
        'campeonato': campeonato,
        'titulo': 'Editar partida',
    })


@login_required
@require_http_methods(['GET', 'POST'])
def partida_delete(request, pk):
    partida = get_object_or_404(Partida.objects.select_related('campeonato'), pk=pk)
    if partida.campeonato.organizador_id != request.user.pk and not request.user.has_perm('campeonatos.delete_partida'):
        raise PermissionDenied
    if request.method == 'POST':
        nome = f'{partida.mandante} x {partida.visitante}'
        campeonato_id = partida.campeonato_id
        partida.delete()
        messages.success(request, f'Partida "{nome}" excluída com sucesso.')
        return redirect('campeonatos:detail', pk=campeonato_id)

    return render(request, 'campeonatos/partida_confirm_delete.html', {'partida': partida})
