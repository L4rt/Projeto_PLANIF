from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import EventoForm, TarefaForm
from .models import Evento, Tarefa

# Liga o "tipo" que vem na URL ao model, ao formulário e ao nome exibido
TIPOS = {
    'evento': (Evento, EventoForm, 'evento'),
    'tarefa': (Tarefa, TarefaForm, 'tarefa'),
}


def _tipo(tipo):
    if tipo not in TIPOS:
        raise Http404('Tipo inválido.')
    return TIPOS[tipo]


@login_required
def inicio(request):
    return render(request, 'agenda/inicio.html')


@login_required
def lista(request):
    # RN01: cada usuário vê apenas os seus compromissos
    contexto = {
        'eventos': Evento.objects.filter(usuario=request.user),
        'tarefas': Tarefa.objects.filter(usuario=request.user),
    }
    return render(request, 'agenda/lista.html', contexto)


@login_required
def criar(request, tipo):
    modelo, formulario, nome = _tipo(tipo)
    form = formulario(request.POST or None)
    if form.is_valid():
        obj = form.save(commit=False)
        obj.usuario = request.user          # dono = usuário logado
        obj.save()
        messages.success(request, f'Novo {nome} salvo.')
        return redirect('lista')
    return render(request, 'agenda/form.html', {'form': form, 'titulo': f'Novo {nome}'})


@login_required
def editar(request, tipo, pk):
    modelo, formulario, nome = _tipo(tipo)
    obj = get_object_or_404(modelo, pk=pk, usuario=request.user)
    form = formulario(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, f'{nome.capitalize()} atualizado.')
        return redirect('lista')
    return render(request, 'agenda/form.html', {'form': form, 'titulo': f'Editar {nome}'})


@login_required
def excluir(request, tipo, pk):
    modelo, formulario, nome = _tipo(tipo)
    obj = get_object_or_404(modelo, pk=pk, usuario=request.user)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, f'{nome.capitalize()} excluído.')
        return redirect('lista')
    return render(request, 'agenda/confirmar_exclusao.html', {'obj': obj, 'nome': nome})


@login_required
@require_POST
def concluir(request, pk):
    tarefa = get_object_or_404(Tarefa, pk=pk, usuario=request.user)
    if tarefa.concluida:
        tarefa.reabrir()
    else:
        tarefa.concluir()
    return redirect('lista')