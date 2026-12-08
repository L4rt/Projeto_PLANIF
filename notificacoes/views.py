from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from usuarios.models import ConfiguracaoUsuario

from .forms import ConfiguracaoNotificacaoForm
from .models import ConfiguracaoNotificacao

from django.views.decorators.http import require_POST

from .servicos import reagendar_usuario, vencidas_do_usuario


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

    lembretes = list(vencidas_do_usuario(request.user).order_by('-data_envio')[:20])

    return render(request, 'notificacoes/notificacoes.html',
                  {'form': form, 'lembretes': lembretes})
    
@login_required
@require_POST
def marcar_lidas(request):
    vencidas_do_usuario(request.user).filter(lida=False).update(lida=True)
    return redirect('notificacoes')