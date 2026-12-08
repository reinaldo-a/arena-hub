from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils.timezone import localdate

from equipes.models import Equipe
from modalidades.models import Modalidade

from .models import Campeonato, Partida


class InscricaoCampeonatoTests(TestCase):
    def setUp(self):
        self.usuario = get_user_model().objects.create_user(username='atleta', first_name='Ana')
        self.client.force_login(self.usuario)
        self.modalidade = Modalidade.objects.create(nome='Tênis')

    def criar_campeonato(self, formato, encerrado=False):
        hoje = localdate()
        return Campeonato.objects.create(
            nome='Copa de Tênis', modalidade=self.modalidade, formato=formato,
            data_inicio=hoje - timedelta(days=2),
            data_fim=hoje - timedelta(days=1) if encerrado else hoje,
        )

    def test_inscricao_individual_usa_a_conta_e_nao_duplica(self):
        campeonato = self.criar_campeonato(Campeonato.Formato.INDIVIDUAL)
        detalhe = reverse('campeonatos:detail', args=[campeonato.pk])
        inscricao = reverse('campeonatos:inscrever', args=[campeonato.pk])

        self.assertContains(self.client.get(detalhe), 'Entrar no campeonato')
        self.assertRedirects(self.client.post(inscricao), detalhe)
        self.assertRedirects(self.client.post(inscricao), detalhe)
        self.assertEqual(campeonato.inscricoes_individuais.get().jogador, self.usuario)
        self.assertContains(self.client.get(detalhe), 'Jogadores inscritos')
        self.assertContains(self.client.get(detalhe), 'Ana')
        self.assertContains(self.client.get(reverse('campeonatos:list')), 'Inscrito')

    def test_inscricao_em_grupo_mostra_equipes_anteriores_e_permite_adicionar_jogadores(self):
        campeonato = self.criar_campeonato(Campeonato.Formato.GRUPO)
        equipe_anterior = Equipe.objects.create(nome='Grupo anterior')
        campeonato.inscricoes.create(equipe=equipe_anterior)
        detalhe = reverse('campeonatos:detail', args=[campeonato.pk])
        inscricao = reverse('campeonatos:inscrever', args=[campeonato.pk])

        self.assertRedirects(self.client.post(inscricao, {'grupo': 'Meu grupo', 'jogadores': 'Lia\nRui'}), detalhe)
        self.assertRedirects(self.client.post(inscricao, {'jogadores': 'Rui\nEva'}), detalhe)
        equipe = campeonato.inscricoes.get(responsavel=self.usuario).equipe
        self.assertEqual(list(equipe.jogadores.values_list('nome', flat=True)), ['Eva', 'Lia', 'Rui'])
        self.assertEqual(campeonato.inscricoes.count(), 2)
        pagina = self.client.get(detalhe)
        for texto in ('Grupos inscritos', 'Grupo anterior', 'Meu grupo', 'Eva', 'Seu grupo está inscrito'):
            self.assertContains(pagina, texto)

    def test_campeonato_encerrado_bloqueia_novas_inscricoes(self):
        campeonato = self.criar_campeonato(Campeonato.Formato.INDIVIDUAL, encerrado=True)
        inscricao = reverse('campeonatos:inscrever', args=[campeonato.pk])
        resposta = self.client.post(inscricao, follow=True)

        self.assertContains(resposta, 'Inscrições encerradas.')
        self.assertFalse(campeonato.inscricoes_individuais.exists())

    def test_usuario_comum_cria_campeonato_e_outra_conta_pode_se_inscrever(self):
        modalidades = Modalidade.objects.filter(nome__in=['Futebol', 'Baralho', 'Sinuca'])
        self.assertEqual(modalidades.count(), 3)
        resposta = self.client.post(reverse('campeonatos:create'), {
            'nome': 'Copa de Sinuca', 'modalidade': modalidades.get(nome='Sinuca').pk,
            'formato': Campeonato.Formato.INDIVIDUAL, 'data_inicio': localdate(), 'data_fim': localdate(),
        })
        campeonato = Campeonato.objects.get(nome='Copa de Sinuca')
        detalhe = reverse('campeonatos:detail', args=[campeonato.pk])
        self.assertRedirects(resposta, detalhe)
        self.assertEqual(campeonato.organizador, self.usuario)
        self.assertContains(self.client.get(detalhe), 'Nova partida')

        outra_conta = get_user_model().objects.create_user(username='convidado')
        self.client.force_login(outra_conta)
        self.assertEqual(self.client.get(reverse('campeonatos:update', args=[campeonato.pk])).status_code, 403)
        self.assertRedirects(self.client.post(reverse('campeonatos:inscrever', args=[campeonato.pk])), detalhe)
        self.assertEqual(campeonato.inscricoes_individuais.get().jogador, outra_conta)

    def test_historico_mostra_apenas_partidas_do_usuario(self):
        campeonato_grupo = self.criar_campeonato(Campeonato.Formato.GRUPO)
        meu_grupo = Equipe.objects.create(nome='Meu grupo')
        grupo_visitante = Equipe.objects.create(nome='Visitantes')
        campeonato_grupo.inscricoes.create(equipe=meu_grupo, responsavel=self.usuario)
        Partida.objects.create(
            campeonato=campeonato_grupo, equipe_casa=grupo_visitante, equipe_visitante=meu_grupo, resultado='2 x 1',
        )
        outro_campeonato = self.criar_campeonato(Campeonato.Formato.GRUPO)
        Partida.objects.create(
            campeonato=outro_campeonato, equipe_casa=meu_grupo, equipe_visitante=grupo_visitante, resultado='9 x 0',
        )
        campeonato_individual = self.criar_campeonato(Campeonato.Formato.INDIVIDUAL)
        campeonato_individual.organizador = self.usuario
        campeonato_individual.save()
        adversario = get_user_model().objects.create_user(username='adversario')
        for jogador in (self.usuario, adversario):
            campeonato_individual.inscricoes_individuais.create(jogador=jogador)
        resposta = self.client.post(
            reverse('partidas:create') + f'?campeonato={campeonato_individual.pk}',
            {'jogador_casa': adversario.pk, 'jogador_visitante': self.usuario.pk, 'resultado': '3 x 4'},
        )
        partida = campeonato_individual.partidas.get()
        self.assertRedirects(resposta, reverse('partidas:detail', args=[partida.pk]))

        historico = self.client.get(reverse('partidas:list'))
        self.assertContains(historico, '2 x 1')
        self.assertContains(historico, '3 x 4')
        self.assertNotContains(historico, '9 x 0')
        filtrado = self.client.get(reverse('partidas:list'), {'campeonato': campeonato_individual.pk})
        self.assertContains(filtrado, '3 x 4')
        self.assertNotContains(filtrado, '2 x 1')
