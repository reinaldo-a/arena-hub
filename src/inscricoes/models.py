from django.db import models

from campeonatos.models import Campeonato
from equipes.models import Equipe


class Inscricao(models.Model):
    campeonato = models.ForeignKey(Campeonato, on_delete=models.CASCADE, related_name='inscricoes')
    equipe = models.ForeignKey(Equipe, on_delete=models.PROTECT, related_name='inscricoes')

    class Meta:
        ordering = ['campeonato__nome', 'equipe__nome', 'pk']
        verbose_name = 'inscrição'
        verbose_name_plural = 'inscrições'
        constraints = [
            models.UniqueConstraint(
                fields=['campeonato', 'equipe'],
                name='inscricao_campeonato_equipe_unica',
            ),
        ]

    def __str__(self):
        return f'{self.equipe} — {self.campeonato}'
