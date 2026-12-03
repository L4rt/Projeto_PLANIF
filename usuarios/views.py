from django.contrib import messages
from django.shortcuts import redirect, render

from notificacoes.models import ConfiguracaoNotificacao

from .forms import CadastroForm
from .models import ConfiguracaoUsuario


# Create your views here.
def usuarios(request):
    return render (request, 'usuarios/usuario.html')

def login(request):
    return render(request, 'usuarios/login.html')

def cadastro(request):
    if request.method == 'POST':
        form = CadastroForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            # Cada usuário nasce com suas configurações (relação 1 para 1)
            config = ConfiguracaoUsuario.objects.create(usuario=usuario)
            ConfiguracaoNotificacao.objects.create(configuracao_usuario=config)
            messages.success(request, 'Conta criada! Entre com seu e-mail e senha.')
            return redirect('login')
    else:
        form = CadastroForm()

    return render(request, 'usuarios/cadastro.html', {'form': form})