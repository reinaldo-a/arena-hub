from django import forms

from .models import Campeonato, Partida


class CampeonatoForm(forms.ModelForm):
    class Meta:
        model = Campeonato
        fields = ['nome', 'modalidade', 'formato', 'data_inicio', 'data_fim']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'autofocus': True}),
            'modalidade': forms.Select(attrs={'class': 'form-select'}),
            'formato': forms.Select(attrs={'class': 'form-select'}),
            'data_inicio': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
            'data_fim': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
        }


class PartidaForm(forms.ModelForm):
    class Meta:
        model = Partida
        fields = ['campeonato', 'equipe_casa', 'equipe_visitante', 'jogador_casa', 'jogador_visitante', 'resultado']
        labels = {
            'equipe_casa': 'Grupo mandante',
            'equipe_visitante': 'Grupo visitante',
            'jogador_casa': 'Jogador mandante',
            'jogador_visitante': 'Jogador visitante',
        }
        widgets = {
            'campeonato': forms.Select(attrs={'class': 'form-select'}),
            'equipe_casa': forms.Select(attrs={'class': 'form-select'}),
            'equipe_visitante': forms.Select(attrs={'class': 'form-select'}),
            'jogador_casa': forms.Select(attrs={'class': 'form-select'}),
            'jogador_visitante': forms.Select(attrs={'class': 'form-select'}),
            'resultado': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, campeonatos, campeonato=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['campeonato'].queryset = campeonatos
        if campeonato is None:
            return
        self.initial['campeonato'] = campeonato.pk
        self.fields['campeonato'].disabled = True

        grupos = campeonato.inscricoes.values('equipe_id')
        jogadores = campeonato.inscricoes_individuais.values('jogador_id')
        for prefixo, inscritos in (('equipe', grupos), ('jogador', jogadores)):
            for lado in ('casa', 'visitante'):
                campo = self.fields[f'{prefixo}_{lado}']
                campo.queryset = campo.queryset.filter(pk__in=inscritos)
                if campeonato.individual != (prefixo == 'jogador'):
                    campo.widget = forms.HiddenInput()
