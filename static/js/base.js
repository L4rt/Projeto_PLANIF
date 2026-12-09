/* =========================================================
   PLANIF - base.js
   Local sugerido no Django: static/js/base.js
   ========================================================= */

(function () {
  "use strict";

  var botaoMenu = document.getElementById("menuToggle");
  var sidebar = document.getElementById("sidebar");
  var overlay = document.getElementById("overlay");
  var larguraMobile = window.matchMedia("(max-width: 800px)");

  // ---------- Alternância entre temas ----------

  var botaoTema = document.getElementById("temaToggle");
  var temaTexto = document.getElementById("temaTexto");
  var temaIcone = document.getElementById("temaIcone");

  // Atualiza o texto e o ícone conforme o tema ativo
  function atualizarBotaoTema() {

    var temaAtual = document.documentElement.dataset.tema;

    if (temaAtual === "escuro") {

      temaTexto.textContent = "Modo claro";
      temaIcone.textContent = "☀️";

      botaoTema.setAttribute("aria-label", "Ativar modo claro");
      botaoTema.setAttribute("aria-pressed", "true");

    } else {

      temaTexto.textContent = "Modo escuro";
      temaIcone.textContent = "🌙";

      botaoTema.setAttribute("aria-label", "Ativar modo escuro");
      botaoTema.setAttribute("aria-pressed", "false");

    }
  }

  if (botaoTema && temaTexto && temaIcone) {

    // Atualiza o botão assim que a página carrega
    atualizarBotaoTema();

    botaoTema.addEventListener("click", function () {

      var temaAtual = document.documentElement.dataset.tema;

      var novoTema = temaAtual === "escuro" ? "claro" : "escuro";

      // Aplica o novo tema
      document.documentElement.dataset.tema = novoTema;

      // Atualiza o botão
      atualizarBotaoTema();

      // Recupera o token CSRF
      var csrfElemento = document.querySelector(
        '#csrfForm input[name="csrfmiddlewaretoken"]'
      );

      if (!csrfElemento) {
        console.error("Token CSRF não encontrado.");
        return;
      }

      var csrfToken = csrfElemento.value;

      // Envia a preferência para o Django
      fetch(botaoTema.dataset.url, {
        method: "POST",

        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
          "X-CSRFToken": csrfToken
        },

        body: new URLSearchParams({
          tema: novoTema
        }),

        credentials: "same-origin"
      })

      .then(function (resposta) {
        if (!resposta.ok) {
          throw new Error("Não foi possível salvar o tema.");
        }

        return resposta.json();
      })

      .then(function (dados) {
        console.log("Tema salvo:", dados.tema);
      })

      .catch(function (erro) {
        console.error("Erro ao salvar o tema:", erro);
      });

    });

  }

    // ---------- Menu de três pontinhos dos calendários ----------
  var botoesMenuCalendario = document.querySelectorAll(".calendario-menu__btn");

  function fecharMenusCalendario(exceto) {
    botoesMenuCalendario.forEach(function (botao) {
      if (botao === exceto) return;
      botao.setAttribute("aria-expanded", "false");
      botao.nextElementSibling.hidden = true;
    });
  }

  botoesMenuCalendario.forEach(function (botao) {
    botao.addEventListener("click", function (evento) {
      evento.stopPropagation();
      var lista = botao.nextElementSibling;
      var abrir = lista.hidden;
      fecharMenusCalendario(botao);
      lista.hidden = !abrir;
      botao.setAttribute("aria-expanded", abrir ? "true" : "false");
    });
  });

  document.addEventListener("click", function () { fecharMenusCalendario(null); });
  document.addEventListener("keydown", function (evento) {
    if (evento.key === "Escape") fecharMenusCalendario(null);
  });

  if (!botaoMenu || !sidebar || !overlay) {
    return;
  }

  function abrirMenu() {
    sidebar.classList.add("is-open");
    overlay.hidden = false;
    document.body.classList.add("menu-aberto");
    botaoMenu.setAttribute("aria-expanded", "true");
    botaoMenu.setAttribute("aria-label", "Fechar menu lateral");
  }

  function fecharMenu() {
    sidebar.classList.remove("is-open");
    overlay.hidden = true;
    document.body.classList.remove("menu-aberto");
    botaoMenu.setAttribute("aria-expanded", "false");
    botaoMenu.setAttribute("aria-label", "Abrir menu lateral");
  }

  function alternarMenu() {
    if (sidebar.classList.contains("is-open")) {
      fecharMenu();
    } else {
      abrirMenu();
    }
  }

  // Botão hambúrguer
  botaoMenu.addEventListener("click", alternarMenu);

  // Clique no fundo escuro fecha o menu
  overlay.addEventListener("click", fecharMenu);

  // Tecla Esc fecha o menu
  document.addEventListener("keydown", function (evento) {
    if (evento.key === "Escape" && sidebar.classList.contains("is-open")) {
      fecharMenu();
      botaoMenu.focus();
    }
  });

  // Ao voltar para a tela grande, garante que o menu volte ao normal
  function aoMudarTamanho(evento) {
    if (!evento.matches) {
      fecharMenu();
    }
  }

  if (larguraMobile.addEventListener) {
    larguraMobile.addEventListener("change", aoMudarTamanho);
  } else {
    // Navegadores mais antigos
    larguraMobile.addListener(aoMudarTamanho);
  }
})();