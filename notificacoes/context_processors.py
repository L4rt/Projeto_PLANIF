from .servicos import vencidas_do_usuario


def notificacoes_nao_lidas(request):
    if not request.user.is_authenticated:
        return {}
    total = vencidas_do_usuario(request.user).filter(lida=False).count()
    return {'notificacoes_nao_lidas': total}