from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import EventoForm, TarefaForm
from .models import Calendario, Evento, Tarefa

from .forms import CalendarioForm
from .utils import calendario_ativo

from datetime import time
from django.urls import reverse




# Liga o "tipo" que vem na URL ao model, ao formulário e ao nome exibido
TIPOS = {
    'evento': (Evento, EventoForm, 'evento'),
    'tarefa': (Tarefa, TarefaForm, 'tarefa'),
}


def _tipo(tipo):
    if tipo not in TIPOS:
        raise Http404('Tipo inválido.')
    return TIPOS[tipo]


# Horários de início das aulas, usados nas linhas da grade
HORARIOS = [time(7, 0), time(8, 50), time(10, 30), time(12, 0),
            time(13, 0), time(14, 50), time(16, 30)]


def _slot(horario):
    """Em qual linha da grade o horário cai (a última aula que já começou)."""
    slot = 0
    for i, inicio in enumerate(HORARIOS):
        if horario >= inicio:
            slot = i
    return slot


@login_required
def inicio(request):
    itens = []
    cal = calendario_ativo(request)

    for tipo, modelo in (('evento', Evento), ('tarefa', Tarefa)):
        for obj in modelo.objects.filter(
            usuario=request.user,
            calendario=cal
        ):
            itens.append({
                'id': obj.pk,
                'titulo': obj.titulo,
                'tipo': tipo,
                'data': obj.data.isoformat(),
                'slot': _slot(obj.horario),
                'url': reverse('editar', args=[tipo, obj.pk]),
            })

    return render(request, 'agenda/inicio.html', {'compromissos': itens})


@login_required
def lista(request):
    # RN01: cada usuário vê apenas os seus compromissos
    cal = calendario_ativo(request)

    contexto = {
        'eventos': Evento.objects.filter(
            usuario=request.user,
            calendario=cal
        ),
        'tarefas': Tarefa.objects.filter(
            usuario=request.user,
            calendario=cal
        ),
    }

    return render(request, 'agenda/lista.html', contexto)

@login_required
def criar(request, tipo):
    modelo, formulario, nome = _tipo(tipo)
    inicial = {c: request.GET[c] for c in ('data', 'horario') if c in request.GET}
    form = formulario(request.POST or None, initial=inicial)
    if form.is_valid():
        obj = form.save(commit=False)
        obj.usuario = request.user                  # dono = usuário logado
        obj.calendario = calendario_ativo(request)  # fica no calendário aberto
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

@login_required
def novo_calendario(request):
    form = CalendarioForm(request.POST or None, usuario=request.user)
    if form.is_valid():
        cal = form.save(commit=False)
        cal.usuario = request.user
        cal.save()
        request.session['calendario_ativo'] = cal.pk   # já abre o novo calendário
        messages.success(request, 'Calendário criado.')
        return redirect('inicio')
    return render(request, 'agenda/form.html',
                  {'form': form, 'titulo': 'Novo calendário'})

@login_required
def editar_calendario(request, pk):
    calendario = get_object_or_404(Calendario, pk=pk, usuario=request.user)
    form = CalendarioForm(request.POST or None, instance=calendario, usuario=request.user)
    if form.is_valid():
        form.save()
        messages.success(request, 'Nome do calendário atualizado.')
        return redirect('inicio')
    return render(request, 'agenda/form.html',
                  {'form': form, 'titulo': 'Editar nome do calendário'})
    
@login_required
def excluir_calendario(request, pk):
    calendario = get_object_or_404(
        Calendario,
        pk=pk,
        usuario=request.user
    )

    # Impede excluir o último calendário
    quantidade_calendarios = Calendario.objects.filter(
        usuario=request.user
    ).count()

    if quantidade_calendarios <= 1:
        messages.error(
            request,
            'Você precisa manter pelo menos um calendário.'
        )
        return redirect('inicio')

    # Conta os compromissos que serão excluídos
    quantidade_eventos = Evento.objects.filter(
        usuario=request.user,
        calendario=calendario
    ).count()

    quantidade_tarefas = Tarefa.objects.filter(
        usuario=request.user,
        calendario=calendario
    ).count()

    if request.method == 'POST':
        nome = calendario.nome

        # Exclui o calendário e seus compromissos relacionados
        calendario.delete()

        # Seleciona outro calendário
        proximo = Calendario.objects.filter(
            usuario=request.user
        ).first()

        request.session['calendario_ativo'] = proximo.pk

        messages.success(
            request,
            f'Calendário "{nome}" excluído com sucesso.'
        )

        return redirect('inicio')

    return render(
        request,
        'agenda/confirmar_exclusao_calendario.html',
        {
            'calendario': calendario,
            'quantidade_eventos': quantidade_eventos,
            'quantidade_tarefas': quantidade_tarefas,
        }
    )