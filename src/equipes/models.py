from django.db import models


class Equipe(models.Model):
    nome = models.CharField(max_length=100)
    escudo = models.ImageField(upload_to='escudos/', blank=True)

    class Meta:
        ordering = ['nome', 'pk']

    def __str__(self):
        return self.nome


class Jogador(models.Model):
    nome = models.CharField(max_length=100)
    equipe = models.ForeignKey(Equipe, on_delete=models.PROTECT, related_name='jogadores')

    class Meta:
        ordering = ['nome', 'pk']
        verbose_name_plural = 'jogadores'

    def __str__(self):
        return self.nome
