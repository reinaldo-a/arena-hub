from django import forms

from campeonatos.models import Campeonato
from equipes.models import Equipe, Jogador

from .models import Inscricao


class InscricaoForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['campeonato'].queryset = Campeonato.objects.filter(formato=Campeonato.Formato.GRUPO)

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


class InscricaoGrupoForm(forms.Form):
    grupo = forms.CharField(
        label='Nome do grupo', max_length=Equipe._meta.get_field('nome').max_length,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
    )
    jogadores = forms.CharField(
        label='Jogadores', max_length=10000, help_text='Informe um nome por linha.',
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
    )

    def __init__(self, *args, inscricao=None, **kwargs):
        super().__init__(*args, **kwargs)
        if inscricao:
            del self.fields['grupo']
            self.fields['jogadores'].label = 'Novos jogadores'

    def clean_jogadores(self):
        nomes = [linha.strip() for linha in self.cleaned_data['jogadores'].splitlines() if linha.strip()]
        limite = Jogador._meta.get_field('nome').max_length
        if any(len(nome) > limite for nome in nomes):
            raise forms.ValidationError(f'Cada nome deve ter no máximo {limite} caracteres.')
        return list(dict.fromkeys(nomes))
