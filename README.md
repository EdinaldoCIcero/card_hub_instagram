# 🃏 CardDeck — Vitrine Mobile & Link na Bio Interativo

Uma página de links e vitrine de projetos **mobile-first**, leve e totalmente personalizável via arquivos JSON. Em vez de uma lista estática de botões, seus visitantes navegam por um **carrossel interativo de cards** dividido por categorias (como Links, Filmes, Livros, Animes, Projetos) com prévia em **Modal** (imagem ou vídeo + descrição + link) antes de sair da página.

O projeto também acompanha um **Editor Visual Desktop em Python (`CustomTkinter`)** para criar e editar categorias, cards e temas sem precisar mexer diretamente no código JSON.

---

## ✨ Funcionalidades

### 🌐 Interface Web (`HTML` / `CSS` / `JS`)
* **Carrossel Mobile-First:** Deslize suave com *scroll-snap*, foco centralizado e indicadores dinâmicos.
* **Múltiplas Categorias:** Navegação rápida por abas suaves acima do carrossel (cada categoria carrega seu próprio arquivo `.json` com cache em memória).
* **Cards Flexíveis:** Suporte tanto para cards tradicionais (**Ícone + Título + Resumo**) quanto para cards **100% Imagem** (capas/banners).
* **Modal de Prévia:** Ao tocar no card em destaque, abre um modal com suporte a **imagem**, **vídeo curto (`.mp4`)**, **descrição** e **botão de ação** (ocultado automaticamente caso não haja link).
* **Tema Personalizável (`tema.json`):** Controle cores, degradês radiais espalhados e uma camada opcional de imagem de fundo centralizada e/ou com desfoque (*blur*).

### 🖥️ Editor Visual Desktop (`editor_json.py`)
* Interface gráfica feita com **CustomTkinter** dividida em abas:
  1. **Perfil & Categorias:** Edite avatar, nome, status, subtítulo e crie/remova abas de categorias.
  2. **Cards por Categoria:** Adicione, duplique, exclua e edite todos os campos dos cards de cada JSON.
  3. **Tema:** Ajuste cores e configurações da imagem de fundo.
* **Backup Automático:** Opção integrada para gerar arquivos `.bak` antes de sobrescrever qualquer JSON.

---

## 📁 Estrutura do Projeto

```text
carddeck/
├── index.html          # Estrutura principal da página
├── style.css           # Estilização responsiva, carrossel, degradês e modal
├── app.js              # Lógica de carregamento dos JSONs, carrossel e modal
├── editor_json.py      # Editor visual desktop em Python (CustomTkinter)
└── datas/              # Arquivos de configuração e conteúdo
    ├── tema.json       # Cores e configurações de fundo
    ├── dados.json      # Perfil principal e lista de categorias
    ├── links.json      # Cards da categoria Links
    ├── filmes.json     # Cards da categoria Filmes
    └── livros.json     # Cards da categoria Livros
```

---

## 🚀 Como Usar

### 1. Rodando a Página Web Localmente
Como o navegador bloqueia requisições `fetch` para arquivos `.json` locais por segurança (CORS), basta subir um servidor HTTP simples na pasta do projeto:

```bash
# Usando Python 3
python -m http.server 8000
```

Depois, abra no navegador: `http://localhost:8000` (dica: use o modo responsivo do DevTools `F12` para visualizar como no celular).

### 2. Usando o Editor Visual de JSONs
Certifique-se de ter o Python 3 instalado e instale a biblioteca `customtkinter`:

```bash
pip install customtkinter
```

Em seguida, execute o editor na raiz do projeto:

```bash
python editor_json.py
```

1. Edite seu perfil ou crie novas categorias na aba **Perfil & Categorias**.
2. Vá para a aba **Cards por Categoria**, selecione a categoria desejada, preencha os dados e clique em **Aplicar Alterações no Card Selecionado**.
3. Ajuste as cores na aba **Tema (tema.json)**.
4. Clique em **Salvar Todos os JSONs** no rodapé.

---

## 🎨 Personalização Rápida (`datas/tema.json`)

Exemplo de configuração de cores e imagem de fundo:

```json
{
  "cores": {
    "fundoBase": "#0b0e17",
    "degrade1": "rgba(110, 138, 255, 0.28)",
    "degrade2": "rgba(186, 95, 255, 0.22)",
    "degrade3": "rgba(32, 201, 151, 0.14)",
    "cardBg": "rgba(22, 27, 42, 0.88)",
    "cardBorda": "rgba(255, 255, 255, 0.12)",
    "texto": "#f5f7fb",
    "textoSecundario": "#a7b1c6",
    "destaque": "#7c9cff"
  },
  "fundoImagem": {
    "ativa": false,
    "url": "assets/fundo.jpg",
    "centralizada": true,
    "blurPx": 10,
    "opacidade": 0.25
  }
}
```

---

## ☁️ Publicando Gratuitamente
Por ser um projeto estático no front-end (`HTML`, `CSS`, `JS` e `JSON`), você pode hospedá-lo gratuitamente em segundos usando:
* **GitHub Pages**
* **Vercel**
* **Netlify**

*(Lembre-se de adicionar `*.bak` ao seu `.gitignore` para não subir arquivos de backup do editor para o repositório.)*