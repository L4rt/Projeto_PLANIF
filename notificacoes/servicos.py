from datetime import datetime, timedelta

from django.utils import timezone

from agenda.models import Evento, Tarefa
from usuarios.models import ConfiguracaoUsuario

from .models import ConfiguracaoNotificacao, Notificacao


def _config_do_usuario(usuario):
    config_usuario, _ = ConfiguracaoUsuario.objects.get_or_create(usuario=usuario)
    config, _ = ConfiguracaoNotificacao.objects.get_or_create(
        configuracao_usuario=config_usuario
    )
    return config


def agendar_lembrete(compromisso):
    """Recria o lembrete pendente de um compromisso, conforme as preferências do dono."""

    # 1) Descarta lembretes pendentes antigos (o horário pode ter mudado).
    #    Os já enviados ficam como histórico.
    compromisso.notificacoes.filter(status=Notificacao.Status.PENDENTE).delete()

    config = _config_do_usuario(compromisso.usuario)

    # 2) Casos em que não há o que agendar
    if not config.ativa:
        return None
    if getattr(compromisso, 'concluida', False):   # tarefa já concluída
        return None

    inicio = timezone.make_aware(
        datetime.combine(compromisso.data, compromisso.horario)
    )
    agora = timezone.now()
    if inicio <= agora:                            # compromisso já começou
        return None

    # 3) Se o aviso ideal já passou, mas o compromisso ainda não, avisa agora
    data_envio = max(inicio - timedelta(minutes=config.antecedencia), agora)

    return Notificacao.objects.create(
        compromisso=compromisso,
        configuracao=config,
        data_envio=data_envio,
        mensagem=(
            f'Lembrete: "{compromisso.titulo}" '
            f'em {compromisso.data:%d/%m} às {compromisso.horario:%H:%M}.'
        ),
    )


def reagendar_usuario(usuario):
    """Refaz os lembretes de todos os compromissos futuros do usuário."""
    hoje = timezone.localdate()
    for modelo in (Evento, Tarefa):
        for compromisso in modelo.objects.filter(usuario=usuario, data__gte=hoje):
            agendar_lembrete(compromisso)
            
            
def vencidas_do_usuario(usuario):
    """Lembretes do usuário cujo horário já chegou (os cancelados ficam de fora)."""
    return Notificacao.objects.filter(
        compromisso__usuario=usuario,
        data_envio__lte=timezone.now(),
    ).exclude(status=Notificacao.Status.CANCELADA)