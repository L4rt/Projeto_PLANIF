from django import forms

from .models import Evento, Tarefa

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