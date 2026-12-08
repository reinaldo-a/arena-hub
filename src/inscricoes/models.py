from django.conf import settings
from django.db import models

from campeonatos.models import Campeonato
from equipes.models import Equipe


class Inscricao(models.Model):
    campeonato = models.ForeignKey(Campeonato, on_delete=models.CASCADE, related_name='inscricoes')
    equipe = models.ForeignKey(Equipe, on_delete=models.PROTECT, related_name='inscricoes')
    responsavel = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['campeonato__nome', 'equipe__nome', 'pk']
        verbose_name = 'inscrição'
        verbose_name_plural = 'inscrições'
        constraints = [
            models.UniqueConstraint(
                fields=['campeonato', 'equipe'],
                name='inscricao_campeonato_equipe_unica',
            ),
            models.UniqueConstraint(
                fields=['campeonato', 'responsavel'],
                name='inscricao_campeonato_responsavel_unico',
            ),
        ]

    def __str__(self):
        return f'{self.equipe} — {self.campeonato}'


class InscricaoIndividual(models.Model):
    campeonato = models.ForeignKey(Campeonato, on_delete=models.CASCADE, related_name='inscricoes_individuais')
    jogador = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    class Meta:
        ordering = ['jogador__first_name', 'jogador__last_name', 'jogador__username']
        constraints = [
            models.UniqueConstraint(
                fields=['campeonato', 'jogador'],
                name='inscricao_individual_campeonato_jogador_unico',
            ),
        ]
