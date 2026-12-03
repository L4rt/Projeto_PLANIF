from .models import Tarefa


def tarefas_pendentes(request):
    """Entrega as tarefas pendentes do usuário logado ao menu lateral."""
    if not request.user.is_authenticated:
        return {}
    pendentes = Tarefa.objects.filter(usuario=request.user, concluida=False)[:8]
    return {'tarefas_pendentes': pendentes}

# Barra lateral ativa