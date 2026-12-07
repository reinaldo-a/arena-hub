from django import forms

from .models import Inscricao


class InscricaoForm(forms.ModelForm):
    class Meta:
        model = Inscricao
        fields = ['campeonato', 'equipe']
        widgets = {
            'campeonato': forms.Select(attrs={'class': 'form-select'}),
            'equipe': forms.Select(attrs={'class': 'form-select'}),
        }
        error_messages = {
            '__all__': {'unique_together': 'Esta equipe já está inscrita neste campeonato.'},
        }
