from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from modalidades.models import Modalidade


class Campeonato(models.Model):
    class Formato(models.TextChoices):
        GRUPO = 'grupo', 'Em grupo'
        INDIVIDUAL = 'individual', 'Individual'

    nome = models.CharField(max_length=100)
    organizador = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    formato = models.CharField(max_length=10, choices=Formato.choices, default=Formato.GRUPO)
    modalidade = models.ForeignKey(
        Modalidade,
        on_delete=models.PROTECT,
        related_name='campeonatos',
    )
    data_inicio = models.DateField('data de início')
    data_fim = models.DateField('data de término')

    class Meta:
        ordering = ['-data_inicio', 'nome']
        verbose_name = 'campeonato'
        verbose_name_plural = 'campeonatos'

    def __str__(self):
        return self.nome

    def clean(self):
        if self.data_inicio and self.data_fim and self.data_fim < self.data_inicio:
            raise ValidationError({'data_fim': 'A data de término não pode ser anterior à data de início.'})
        if not self._state.adding:
            formato_anterior = Campeonato.objects.filter(pk=self.pk).values_list('formato', flat=True).first()
            if self.formato != formato_anterior and (
                self.inscricoes.exists() or self.inscricoes_individuais.exists() or self.partidas.exists()
            ):
                raise ValidationError({'formato': 'O formato não pode mudar após o cadastro de inscrições ou partidas.'})

    @property
    def individual(self):
        return self.formato == self.Formato.INDIVIDUAL


class Partida(models.Model):
    campeonato = models.ForeignKey(Campeonato, on_delete=models.CASCADE, related_name='partidas')
    equipe_casa = models.ForeignKey(
        'equipes.Equipe', on_delete=models.PROTECT, related_name='partidas_em_casa', null=True, blank=True,
    )
    equipe_visitante = models.ForeignKey(
        'equipes.Equipe', on_delete=models.PROTECT, related_name='partidas_como_visitante', null=True, blank=True,
    )
    jogador_casa = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='partidas_individuais_em_casa',
        null=True, blank=True,
    )
    jogador_visitante = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='partidas_individuais_como_visitante',
        null=True, blank=True,
    )
    resultado = models.CharField(max_length=20, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(equipe_casa=models.F('equipe_visitante')),
                name='partida_equipes_distintas',
            ),
            models.CheckConstraint(
                condition=~models.Q(jogador_casa=models.F('jogador_visitante')),
                name='partida_jogadores_distintos',
            ),
            models.CheckConstraint(
                condition=models.Q(
                    equipe_casa__isnull=False, equipe_visitante__isnull=False,
                    jogador_casa__isnull=True, jogador_visitante__isnull=True,
                ) | models.Q(
                    equipe_casa__isnull=True, equipe_visitante__isnull=True,
                    jogador_casa__isnull=False, jogador_visitante__isnull=False,
                ),
                name='partida_dupla_do_mesmo_formato',
            ),
        ]

    @property
    def mandante(self):
        return self.equipe_casa or self.jogador_casa.get_full_name() or self.jogador_casa.username

    @property
    def visitante(self):
        return self.equipe_visitante or self.jogador_visitante.get_full_name() or self.jogador_visitante.username

    def __str__(self):
        return f'{self.mandante} x {self.visitante} — {self.campeonato}'

    def clean(self):
        if not self.campeonato_id:
            return
        if self.campeonato.individual:
            participantes = (self.jogador_casa_id, self.jogador_visitante_id)
            misturado = self.equipe_casa_id or self.equipe_visitante_id
            inscritos = self.campeonato.inscricoes_individuais
            campo = 'jogador_id'
        else:
            participantes = (self.equipe_casa_id, self.equipe_visitante_id)
            misturado = self.jogador_casa_id or self.jogador_visitante_id
            inscritos = self.campeonato.inscricoes
            campo = 'equipe_id'
        if misturado or not all(participantes):
            raise ValidationError('Selecione dois participantes de acordo com o formato do campeonato.')
        if participantes[0] == participantes[1]:
            raise ValidationError('Os participantes da partida devem ser diferentes.')
        if inscritos.filter(**{f'{campo}__in': participantes}).count() != 2:
            raise ValidationError('Os dois participantes devem estar inscritos neste campeonato.')
