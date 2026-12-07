from django import forms

from .models import Equipe


class EquipeForm(forms.ModelForm):
    class Meta:
        model = Equipe
        fields = ['nome', 'escudo']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'escudo': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }
