from django import forms

from .models import Evento, Tarefa, Calendario

CAMPOS = ['titulo', 'descricao', 'data', 'horario', 'prioridade']

WIDGETS = {
    'data': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
    'horario': forms.TimeInput(attrs={'type': 'time'}, format='%H:%M'),
    'descricao': forms.Textarea(attrs={'rows': 3}),
}


class EventoForm(forms.ModelForm):
    class Meta:
        model = Evento
        fields = CAMPOS
        widgets = WIDGETS


class TarefaForm(forms.ModelForm):
    class Meta:
        model = Tarefa
        fields = CAMPOS
        widgets = WIDGETS

class CalendarioForm(forms.ModelForm):
    class Meta:
        model = Calendario
        fields = ['nome']

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.usuario = usuario

    def clean_nome(self):
        nome = self.cleaned_data['nome'].strip()
        if Calendario.objects.filter(usuario=self.usuario, nome__iexact=nome).exists():
            raise forms.ValidationError('Você já tem um calendário com esse nome.')
        return nome