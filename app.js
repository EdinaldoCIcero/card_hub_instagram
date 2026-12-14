let cardAtivoIndex = 0;
let ultimoElementoFocado = null;
const cacheCategorias = {};

async function iniciar() {
  const backdrop = document.getElementById("modalBackdrop");
  if (backdrop) {
    backdrop.inert = true;
  }

  try {
    const [resTema, resDados] = await Promise.all([
      fetch("datas/tema.json"),
      fetch("datas/dados.json")
    ]);

    if (!resTema.ok || !resDados.ok) {
      throw new Error("Falha ao carregar arquivos JSON");
    }

    const tema = await resTema.json();
    const dados = await resDados.json();

    aplicarTema(tema);
    renderPerfil(dados.perfil);
    configurarModal();

    if (Array.isArray(dados.categorias) && dados.categorias.length > 0) {
      renderCategorias(dados.categorias);
    } else {
      renderCarrossel(dados.cards || []);
    }
  } catch (err) {
    console.error(err);
    document.getElementById("topoAvatar").innerHTML =
      "<p>Erro ao carregar dados. Verifique o servidor local e os arquivos JSON.</p>";
  }
}

function aplicarTema(tema) {
  const root = document.documentElement;
  const c = tema.cores || {};

  if (c.fundoBase) root.style.setProperty("--fundo-base", c.fundoBase);
  if (c.degrade1) root.style.setProperty("--degrade-1", c.degrade1);
  if (c.degrade2) root.style.setProperty("--degrade-2", c.degrade2);
  if (c.degrade3) root.style.setProperty("--degrade-3", c.degrade3);
  if (c.cardBg) root.style.setProperty("--card-bg", c.cardBg);
  if (c.cardBorda) root.style.setProperty("--card-borda", c.cardBorda);
  if (c.texto) root.style.setProperty("--texto", c.texto);
  if (c.textoSecundario) root.style.setProperty("--texto-sec", c.textoSecundario);
  if (c.destaque) root.style.setProperty("--destaque", c.destaque);

  const img = tema.fundoImagem || {};
  if (img.ativa && img.url) {
    root.style.setProperty("--bg-img-url", `url("${img.url}")`);
    root.style.setProperty("--bg-img-pos", img.centralizada ? "center center" : "top center");
    root.style.setProperty("--bg-img-size", img.centralizada ? "contain" : "cover");
    root.style.setProperty("--bg-img-blur", `${img.blurPx ?? 0}px`);
    root.style.setProperty("--bg-img-opacity", String(img.opacidade ?? 0.25));
  } else {
    root.style.setProperty("--bg-img-url", "none");
  }
}

function renderPerfil(perfil) {
  document.getElementById("topoAvatar").innerHTML = `
    <img src="${perfil.avatar}" alt="${perfil.nome}" />
    <span class="badge-status">${perfil.status}</span>
    <h1>${perfil.nome}</h1>
    <p>${perfil.subtitulo}</p>
  `;
}

async function carregarCategoria(cat, botaoEl = null) {
  if (!cat || !cat.arquivo) return;

  document.querySelectorAll(".cat-btn").forEach((btn) => {
    btn.classList.toggle("ativo", btn === botaoEl);
  });

  if (!cacheCategorias[cat.arquivo]) {
    const res = await fetch(cat.arquivo);
    if (!res.ok) {
      throw new Error(`Falha ao carregar ${cat.arquivo}`);
    }
    cacheCategorias[cat.arquivo] = await res.json();
  }

  const dadosCat = cacheCategorias[cat.arquivo];
  const trilha = document.getElementById("carrossel");
  cardAtivoIndex = 0;
  trilha.scrollLeft = 0;

  renderCarrossel(dadosCat.cards || []);
}

function renderCategorias(categorias = []) {
  const bar = document.getElementById("categoriasBar");
  if (!bar) return;

  if (!categorias.length) {
    bar.innerHTML = "";
    return;
  }

  bar.innerHTML = categorias
    .map(
      (cat, idx) => `
      <button type="button" class="cat-btn ${idx === 0 ? "ativo" : ""}" data-idx="${idx}">
        <span>${cat.icone || ""}</span>
        <span>${cat.label}</span>
      </button>
    `
    )
    .join("");

  const botoes = [...bar.querySelectorAll(".cat-btn")];
  botoes.forEach((btn, idx) => {
    btn.addEventListener("click", async () => {
      try {
        await carregarCategoria(categorias[idx], btn);
      } catch (err) {
        console.error(err);
      }
    });
  });

  carregarCategoria(categorias[0], botoes[0]).catch(console.error);
}

function renderCarrossel(cards) {
  const trilha = document.getElementById("carrossel");
  const pontosBox = document.getElementById("indicadores");

  trilha.innerHTML = cards
    .map((card, idx) => {
      const temImagemCard = Boolean(card.cardImagem && card.cardImagem.trim() !== "");

      const conteudoCard = temImagemCard
        ? `
          <div class="slide-midia-cheia">
            <img src="${card.cardImagem}" alt="${card.cardImagemAlt || card.titulo || "Card"}" loading="lazy" />
          </div>
        `
        : `
          <div class="slide-icone">${card.icone || "✨"}</div>
          <strong>${card.titulo}</strong>
          <span>${card.resumo}</span>
        `;

      return `
        <button
          type="button"
          class="slide-card ${temImagemCard ? "slide-card--imagem" : ""} ${idx === 0 ? "ativo" : ""}"
          data-index="${idx}"
        >
          ${conteudoCard}
        </button>
      `;
    })
    .join("");

  pontosBox.innerHTML = cards
    .map((_, idx) => `<span class="ponto ${idx === 0 ? "ativo" : ""}"></span>`)
    .join("");

  const slideEls = [...trilha.querySelectorAll(".slide-card")];

  slideEls.forEach((el, idx) => {
    el.addEventListener("click", () => {
      if (idx === cardAtivoIndex) {
        abrirModal(cards[idx], el);
      } else {
        el.scrollIntoView({ behavior: "smooth", inline: "center", block: "nearest" });
      }
    });
  });

  let scrollTick = false;
  trilha.onscroll = () => {
    if (scrollTick) return;
    scrollTick = true;

    requestAnimationFrame(() => {
      const centroTrilha = trilha.scrollLeft + trilha.clientWidth / 2;
      let melhorIdx = 0;
      let menorDistancia = Infinity;

      slideEls.forEach((el, idx) => {
        const centroCard = el.offsetLeft + el.clientWidth / 2;
        const dist = Math.abs(centroTrilha - centroCard);
        if (dist < menorDistancia) {
          menorDistancia = dist;
          melhorIdx = idx;
        }
      });

      cardAtivoIndex = melhorIdx;
      slideEls.forEach((el, idx) => el.classList.toggle("ativo", idx === melhorIdx));
      [...pontosBox.children].forEach((p, idx) => p.classList.toggle("ativo", idx === melhorIdx));
      scrollTick = false;
    });
  };
}

function abrirModal(card, gatilhoEl = null) {
  ultimoElementoFocado = gatilhoEl || document.activeElement;

  const backdrop = document.getElementById("modalBackdrop");
  const midiaBox = document.getElementById("modalMidia");
  const tituloEl = document.getElementById("modalTitulo");
  const descEl = document.getElementById("modalDescricao");
  const botaoEl = document.getElementById("modalBotao");

  midiaBox.innerHTML = "";
  if (card.midiaTipo === "imagem" && card.midiaUrl) {
    midiaBox.innerHTML = `<img src="${card.midiaUrl}" alt="${card.titulo}" />`;
  } else if (card.midiaTipo === "video" && card.midiaUrl) {
    midiaBox.innerHTML = `<video src="${card.midiaUrl}" controls playsinline autoplay muted></video>`;
  }

  tituloEl.textContent = card.titulo;
  descEl.textContent = card.descricao || "";

  if (card.url && card.url.trim() !== "") {
    botaoEl.style.display = "block";
    botaoEl.textContent = card.botaoTexto || "Acessar";
    botaoEl.href = card.url;
  } else {
    botaoEl.style.display = "none";
  }

  backdrop.inert = false;
  backdrop.classList.add("aberto");
  backdrop.setAttribute("aria-hidden", "false");

  document.getElementById("modalFechar").focus();
}

function fecharModal() {
  const backdrop = document.getElementById("modalBackdrop");
  const video = backdrop.querySelector("video");
  if (video) {
    video.pause();
    video.removeAttribute("src");
    video.load();
  }

  if (document.activeElement && backdrop.contains(document.activeElement)) {
    document.activeElement.blur();
  }

  backdrop.classList.remove("aberto");
  backdrop.setAttribute("aria-hidden", "true");
  backdrop.inert = true;

  if (ultimoElementoFocado && typeof ultimoElementoFocado.focus === "function") {
    ultimoElementoFocado.focus();
    ultimoElementoFocado = null;
  }
}

function configurarModal() {
  const backdrop = document.getElementById("modalBackdrop");
  document.getElementById("modalFechar").addEventListener("click", fecharModal);
  backdrop.addEventListener("click", (e) => {
    if (e.target === backdrop) fecharModal();
  });
}

iniciar();