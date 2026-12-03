from django.contrib.auth.decorators import login_required
from django.shortcuts import render

# Create your views here.
@login_required
def notificacoes(request):
    return render (request, 'notificacoes/notificacoes.html')