from django import forms

from .models import Equipe, Jogador


class EquipeForm(forms.ModelForm):
    class Meta:
        model = Equipe
        fields = ['nome', 'escudo']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'escudo': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }


class JogadorForm(forms.ModelForm):
    class Meta:
        model = Jogador
        fields = ['nome', 'equipe']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'equipe': forms.Select(attrs={'class': 'form-select'}),
        }
