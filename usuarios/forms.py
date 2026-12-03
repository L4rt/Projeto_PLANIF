from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Usuario


class CadastroForm(UserCreationForm):
    """Cadastro de usuário. A senha é validada e salva com hash."""

    perfil = forms.ChoiceField(
        choices=[('aluno', 'Aluno'), ('professor', 'Professor')],
        initial='aluno',
    )

    class Meta:
        model = Usuario
        fields = ('nome', 'email')

    def clean_nome(self):
        nome = ' '.join(self.cleaned_data['nome'].split())
        if len(nome.split()) < 2:
            raise forms.ValidationError('Digite nome e sobrenome.')
        return nome

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if Usuario.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Já existe uma conta com este e-mail.')
        return email

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.tipo = self.cleaned_data['perfil'].upper()
        if commit:
            usuario.save()
        return usuario