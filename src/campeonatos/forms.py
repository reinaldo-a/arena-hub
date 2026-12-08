from django import forms

from .models import Campeonato, Partida


class CampeonatoForm(forms.ModelForm):
    class Meta:
        model = Campeonato
        fields = ['nome', 'modalidade', 'data_inicio', 'data_fim']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'autofocus': True}),
            'modalidade': forms.Select(attrs={'class': 'form-select'}),
            'data_inicio': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
            'data_fim': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
        }


class PartidaForm(forms.ModelForm):
    class Meta:
        model = Partida
        fields = ['campeonato', 'equipe_casa', 'equipe_visitante', 'resultado']
        labels = {
            'equipe_casa': 'Equipe mandante',
            'equipe_visitante': 'Equipe visitante',
        }
        help_texts = {
            'resultado': 'Opcional. Exemplo: 2 x 1.',
        }
        widgets = {
            'campeonato': forms.Select(attrs={'class': 'form-select'}),
            'equipe_casa': forms.Select(attrs={'class': 'form-select'}),
            'equipe_visitante': forms.Select(attrs={'class': 'form-select'}),
            'resultado': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        campeonato = cleaned_data.get('campeonato')
        casa = cleaned_data.get('equipe_casa')
        visitante = cleaned_data.get('equipe_visitante')

        if casa and visitante and casa == visitante:
            self.add_error('equipe_visitante', 'A equipe visitante deve ser diferente da mandante.')

        if campeonato:
            for campo, equipe in (('equipe_casa', casa), ('equipe_visitante', visitante)):
                if equipe and not campeonato.inscricoes.filter(equipe=equipe).exists():
                    self.add_error(campo, f'A equipe "{equipe}" não está inscrita neste campeonato.')

        return cleaned_data
