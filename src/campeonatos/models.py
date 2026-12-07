from django.core.exceptions import ValidationError
from django.db import models

from modalidades.models import Modalidade


class Campeonato(models.Model):
    nome = models.CharField(max_length=100)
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


class Partida(models.Model):
    campeonato = models.ForeignKey(Campeonato, on_delete=models.CASCADE, related_name='partidas')
    equipe_casa = models.ForeignKey('equipes.Equipe', on_delete=models.PROTECT, related_name='partidas_em_casa')
    equipe_visitante = models.ForeignKey(
        'equipes.Equipe', on_delete=models.PROTECT, related_name='partidas_como_visitante',
    )
    resultado = models.CharField(max_length=20, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(equipe_casa=models.F('equipe_visitante')),
                name='partida_equipes_distintas',
            ),
        ]

    def __str__(self):
        return f'{self.equipe_casa} x {self.equipe_visitante} — {self.campeonato}'
