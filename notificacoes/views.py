from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from usuarios.models import ConfiguracaoUsuario

from .forms import ConfiguracaoNotificacaoForm
from .models import ConfiguracaoNotificacao


@login_required
def notificacoes(request):
    config_usuario, _ = ConfiguracaoUsuario.objects.get_or_create(usuario=request.user)
    config, _ = ConfiguracaoNotificacao.objects.get_or_create(
        configuracao_usuario=config_usuario
    )

    if request.method == 'POST':
        form = ConfiguracaoNotificacaoForm(request.POST, instance=config)
        if form.is_valid():
            form.save()
            messages.success(request, 'Preferências de notificação salvas!')
            return redirect('notificacoes')
    else:
        form = ConfiguracaoNotificacaoForm(instance=config)

    return render(request, 'notificacoes/notificacoes.html', {'form': form})