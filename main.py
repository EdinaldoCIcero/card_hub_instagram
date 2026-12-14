import json
import shutil
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class EditorProjetoJSON(ctk.CTk):
    def __init__(self, pasta_projeto: Path):
        super().__init__()
        self.title("Editor JSON — Link Bot Carrossel")
        self.geometry("980x700")
        self.minsize(820, 580)

        self.pasta_projeto = pasta_projeto
        self.pasta_datas = self.pasta_projeto / "datas"

        self.dados_principais = {
            "perfil": {
                "avatar": "",
                "nome": "",
                "subtitulo": "",
                "status": "Online",
            },
            "categorias": [],
            "cards": [],
        }
        self.tema_dados = {
            "cores": {},
            "fundoImagem": {
                "ativa": False,
                "url": "",
                "centralizada": True,
                "blurPx": 0,
                "opacidade": 0.25,
            },
        }

        self.cards_categoria_atual = []
        self.arquivo_categoria_atual = None
        self.card_selecionado_idx = None

        self._construir_topo()
        self._construir_abas()
        self._construir_rodape()

        self.carregar_tudo()

    def _construir_topo(self):
        topo = ctk.CTkFrame(self)
        topo.pack(fill="x", padx=14, pady=(12, 6))

        ctk.CTkLabel(topo, text="Pasta do Projeto:", font=("Segoe UI", 12, "bold")).pack(
            side="left", padx=(10, 6)
        )
        self.lbl_pasta = ctk.CTkLabel(
            topo, text=str(self.pasta_projeto), text_color="#9aa5be", anchor="w"
        )
        self.lbl_pasta.pack(side="left", fill="x", expand=True)

        ctk.CTkButton(
            topo, text="Trocar Pasta", width=110, command=self._escolher_pasta
        ).pack(side="right", padx=6)
        ctk.CTkButton(
            topo, text="Recarregar", width=100, fg_color="#374151", hover_color="#4b5563",
            command=self.carregar_tudo
        ).pack(side="right", padx=(0, 6))


    def _construir_abas(self):
        self.abas = ctk.CTkTabview(self, command=self._ao_mudar_aba)
        self.abas.pack(fill="both", expand=True, padx=14, pady=6)

        self.aba_perfil = self.abas.add("Perfil & Categorias")
        self.aba_cards = self.abas.add("Cards por Categoria")
        self.aba_tema = self.abas.add("Tema (tema.json)")

        self._montar_aba_perfil()
        self._montar_aba_cards()
        self._montar_aba_tema()


    def _ao_mudar_aba(self):
        aba_atual = self.abas.get()
        if aba_atual == "Cards por Categoria":
            # Sincroniza o que foi digitado na aba Perfil & Categorias
            self.dados_principais["categorias"] = self._coletar_categorias_ui()
            self._atualizar_seletor_categorias()


    def _construir_rodape(self):
        rodape = ctk.CTkFrame(self)
        rodape.pack(fill="x", padx=14, pady=(6, 12))

        self.var_backup = tk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            rodape, text="Criar backup (.bak) ao salvar", variable=self.var_backup
        ).pack(side="left", padx=10)

        self.lbl_status = ctk.CTkLabel(rodape, text="", text_color="#6ee7b7")
        self.lbl_status.pack(side="left", padx=12)

        ctk.CTkButton(
            rodape,
            text="Salvar Todos os JSONs",
            height=36,
            font=("Segoe UI", 13, "bold"),
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            command=self.salvar_tudo,
        ).pack(side="right", padx=10, pady=6)

    # ---------------- ABA 1: PERFIL & CATEGORIAS ----------------
    def _montar_aba_perfil(self):
        frame_perfil = ctk.CTkFrame(self.aba_perfil)
        frame_perfil.pack(fill="x", padx=8, pady=8)

        ctk.CTkLabel(frame_perfil, text="Perfil do Bot / Criador", font=("Segoe UI", 14, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", padx=12, pady=(10, 6)
        )

        self.entradas_perfil = {}
        campos_perfil = [
            ("avatar", "URL / Caminho Avatar:"),
            ("nome", "Nome:"),
            ("subtitulo", "Subtítulo:"),
            ("status", "Status:"),
        ]
        for i, (chave, rotulo) in enumerate(campos_perfil, start=1):
            ctk.CTkLabel(frame_perfil, text=rotulo).grid(row=i, column=0, sticky="w", padx=12, pady=4)
            ent = ctk.CTkEntry(frame_perfil)
            ent.grid(row=i, column=1, sticky="ew", padx=12, pady=4)
            self.entradas_perfil[chave] = ent

        frame_perfil.columnconfigure(1, weight=1)

        frame_cats = ctk.CTkFrame(self.aba_perfil)
        frame_cats.pack(fill="both", expand=True, padx=8, pady=(4, 8))

        topo_cats = ctk.CTkFrame(frame_cats, fg_color="transparent")
        topo_cats.pack(fill="x", padx=10, pady=(10, 4))

        ctk.CTkLabel(
            topo_cats, text="Categorias (cada uma aponta para um JSON)", font=("Segoe UI", 14, "bold")
        ).pack(side="left")

        ctk.CTkButton(
            topo_cats, text="+ Nova Categoria", width=130, command=self._adicionar_categoria
        ).pack(side="right")

        self.scroll_cats = ctk.CTkScrollableFrame(frame_cats)
        self.scroll_cats.pack(fill="both", expand=True, padx=10, pady=(4, 10))
        self.linhas_categorias = []

    def _render_linhas_categorias(self):
        for widget in self.scroll_cats.winfo_children():
            widget.destroy()
        self.linhas_categorias.clear()

        for idx, cat in enumerate(self.dados_principais.get("categorias", [])):
            linha = ctk.CTkFrame(self.scroll_cats)
            linha.pack(fill="x", pady=4, padx=4)

            ent_icone = ctk.CTkEntry(linha, width=55, placeholder_text="🔗")
            ent_icone.insert(0, cat.get("icone", ""))
            ent_icone.pack(side="left", padx=4, pady=6)

            ent_label = ctk.CTkEntry(linha, width=130, placeholder_text="Rótulo")
            ent_label.insert(0, cat.get("label", ""))
            ent_label.pack(side="left", padx=4, pady=6)

            ent_id = ctk.CTkEntry(linha, width=110, placeholder_text="id")
            ent_id.insert(0, cat.get("id", ""))
            ent_id.pack(side="left", padx=4, pady=6)

            ent_arq = ctk.CTkEntry(linha, placeholder_text="datas/links.json")
            ent_arq.insert(0, cat.get("arquivo", ""))
            ent_arq.pack(side="left", fill="x", expand=True, padx=4, pady=6)

            btn_del = ctk.CTkButton(
                linha,
                text="✕",
                width=34,
                fg_color="#7f1d1d",
                hover_color="#991b1b",
                command=lambda i=idx: self._remover_categoria(i),
            )
            btn_del.pack(side="right", padx=(4, 6), pady=6)

            self.linhas_categorias.append({
                "icone": ent_icone,
                "label": ent_label,
                "id": ent_id,
                "arquivo": ent_arq,
            })


    #---- add
    def _normalizar_arquivo_categoria(self, nome_ou_caminho: str, fallback_id: str = "categoria") -> str:
        texto = (nome_ou_caminho or "").strip().replace("\\", "/")
        if not texto:
            texto = f"{fallback_id}.json"

        # Pega apenas o nome final do arquivo para não vazar pastas externas
        nome_arquivo = Path(texto).name.strip()
        if not nome_arquivo:
            nome_arquivo = f"{fallback_id}.json"

        if not nome_arquivo.lower().endswith(".json"):
            nome_arquivo = f"{nome_arquivo}.json"

        # Remove espaços extras no nome do arquivo
        nome_arquivo = nome_arquivo.replace(" ", "_")
        return f"datas/{nome_arquivo}"


    ###
    def _coletar_categorias_ui(self):
        resultado = []
        for idx, item in enumerate(self.linhas_categorias, start=1):
            label = item["label"].get().strip()
            cat_id = (
                item["id"].get().strip().lower().replace(" ", "-")
                or (label.lower().replace(" ", "-") if label else f"categoria-{idx}")
            )
            icone = item["icone"].get().strip()
            arq_normalizado = self._normalizar_arquivo_categoria(item["arquivo"].get(), cat_id)

            # Atualiza visualmente o campo na UI para já mostrar datas/nome.json limpo
            item["arquivo"].delete(0, "end")
            item["arquivo"].insert(0, arq_normalizado)

            if label or item["arquivo"].get().strip():
                resultado.append({
                    "id": cat_id,
                    "label": label or cat_id,
                    "icone": icone,
                    "arquivo": arq_normalizado,
                })
        return resultado


    def _adicionar_categoria(self):
        self.dados_principais["categorias"] = self._coletar_categorias_ui()
        numero = len(self.dados_principais["categorias"]) + 1
        nova_cat = {
            "id": f"categoria-{numero}",
            "label": f"Nova Aba {numero}",
            "icone": "✨",
            "arquivo": f"datas/categoria_{numero}.json",
        }
        self.dados_principais["categorias"].append(nova_cat)

        # Cria o arquivo JSON dentro de datas/ imediatamente
        caminho_novo = self.pasta_projeto / nova_cat["arquivo"]
        caminho_novo.parent.mkdir(parents=True, exist_ok=True)
        if not caminho_novo.exists():
            caminho_novo.write_text(
                json.dumps({"cards": []}, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )

        self._render_linhas_categorias()
        novo_idx = len(self.dados_principais["categorias"]) - 1
        self._atualizar_seletor_categorias(selecionar_idx=novo_idx)
        self._set_status(f"Categoria criada em {nova_cat['arquivo']}")



    def _remover_categoria(self, idx):
        self.dados_principais["categorias"] = self._coletar_categorias_ui()
        if 0 <= idx < len(self.dados_principais["categorias"]):
            self.dados_principais["categorias"].pop(idx)
        self._render_linhas_categorias()
        self._atualizar_seletor_categorias()




    # ---------------- ABA 2: CARDS POR CATEGORIA ----------------
    def _montar_aba_cards(self):
        barra_top = ctk.CTkFrame(self.aba_cards)
        barra_top.pack(fill="x", padx=8, pady=(8, 4))

        ctk.CTkLabel(barra_top, text="JSON da Categoria:", font=("Segoe UI", 12, "bold")).pack(
            side="left", padx=(10, 6)
        )
        self.combo_categoria = ctk.CTkComboBox(
            barra_top, values=[], width=260, command=self._ao_trocar_combo_categoria
        )
        self.combo_categoria.pack(side="left", padx=4)

        ctk.CTkButton(
            barra_top, text="+ Novo Card", width=110, command=self._novo_card
        ).pack(side="right", padx=6)
        ctk.CTkButton(
            barra_top, text="Duplicar", width=95, fg_color="#374151", hover_color="#4b5563",
            command=self._duplicar_card
        ).pack(side="right", padx=4)
        ctk.CTkButton(
            barra_top, text="Excluir Card", width=105, fg_color="#7f1d1d", hover_color="#991b1b",
            command=self._excluir_card
        ).pack(side="right", padx=4)

        corpo = ctk.CTkFrame(self.aba_cards, fg_color="transparent")
        corpo.pack(fill="both", expand=True, padx=8, pady=(4, 8))

        painel_esq = ctk.CTkFrame(corpo, width=230)
        painel_esq.pack(side="left", fill="y", padx=(0, 8))
        painel_esq.pack_propagate(False)

        ctk.CTkLabel(painel_esq, text="Cards", font=("Segoe UI", 13, "bold")).pack(
            anchor="w", padx=10, pady=(10, 6)
        )
        self.lista_cards_frame = ctk.CTkScrollableFrame(painel_esq)
        self.lista_cards_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        painel_dir = ctk.CTkScrollableFrame(corpo)
        painel_dir.pack(side="right", fill="both", expand=True)

        self.campos_card = {}
        def add_campo(label_txt, chave, altura=1, opcoes=None):
            row = len(self.campos_card)
            ctk.CTkLabel(painel_dir, text=label_txt).grid(row=row, column=0, sticky="nw", padx=10, pady=5)
            if opcoes is not None:
                widget = ctk.CTkComboBox(painel_dir, values=opcoes)
            elif altura > 1:
                widget = ctk.CTkTextbox(painel_dir, height=altura)
            else:
                widget = ctk.CTkEntry(painel_dir)
            widget.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
            self.campos_card[chave] = widget

        painel_dir.columnconfigure(1, weight=1)

        add_campo("ID:", "id")
        add_campo("Ícone (ex: 🎮):", "icone")
        add_campo("Imagem do Card (opcional):", "cardImagem")
        add_campo("Texto Alt da Imagem do Card:", "cardImagemAlt")
        add_campo("Título:", "titulo")
        add_campo("Resumo curto:", "resumo")
        add_campo("Tipo de Mídia no Modal:", "midiaTipo", opcoes=["nenhum", "imagem", "video"])
        add_campo("URL / Arquivo da Mídia (Modal):", "midiaUrl")
        add_campo("Descrição no Modal:", "descricao", altura=90)
        add_campo("Texto do Botão:", "botaoTexto")
        add_campo("URL do Botão (vazio = oculta):", "url")

        ctk.CTkButton(
            painel_dir,
            text="Aplicar Alterações no Card Selecionado",
            command=self._aplicar_alteracoes_card,
        ).grid(row=len(self.campos_card), column=0, columnspan=2, pady=12, padx=10, sticky="e")


    def _atualizar_seletor_categorias(self, selecionar_idx: int = 0):
        cats = self.dados_principais.get("categorias", [])
        nomes = [f"{c.get('label', 'Sem nome')} ({c.get('arquivo', '')})" for c in cats]
        if not nomes:
            nomes = ["Links (datas/links.json)"]
            selecionar_idx = 0

        selecionar_idx = max(0, min(selecionar_idx, len(nomes) - 1))
        self.combo_categoria.configure(values=nomes)
        self.combo_categoria.set(nomes[selecionar_idx])
        self._carregar_arquivo_categoria_por_indice(selecionar_idx)


    def _ao_trocar_combo_categoria(self, escolha: str):
        # Sincroniza antes de trocar
        self.dados_principais["categorias"] = self._coletar_categorias_ui()
        cats = self.dados_principais.get("categorias", [])
        nomes = [f"{c.get('label', 'Sem nome')} ({c.get('arquivo', '')})" for c in cats]

        if escolha in nomes:
            self._carregar_arquivo_categoria_por_indice(nomes.index(escolha))
            return

        # Se vier no formato "Label (datas/arquivo.json)", extrai o que está entre parênteses
        if "(" in escolha and escolha.endswith(")"):
            dentro = escolha.rsplit("(", 1)[-1][:-1].strip()
            nome_limpo = Path(dentro).name
        else:
            nome_limpo = Path(escolha).name

        if not nome_limpo.lower().endswith(".json"):
            nome_limpo += ".json"

        self._carregar_arquivo_categoria(self.pasta_datas / nome_limpo)


     #--------------
    def _ao_trocar_combo_categoria(self, escolha: str):
        # Sincroniza antes de trocar
        self.dados_principais["categorias"] = self._coletar_categorias_ui()
        cats = self.dados_principais.get("categorias", [])
        nomes = [f"{c.get('label', 'Sem nome')} ({c.get('arquivo', '')})" for c in cats]

        if escolha in nomes:
            self._carregar_arquivo_categoria_por_indice(nomes.index(escolha))
            return

        # Se vier no formato "Label (datas/arquivo.json)", extrai o que está entre parênteses
        if "(" in escolha and escolha.endswith(")"):
            dentro = escolha.rsplit("(", 1)[-1][:-1].strip()
            nome_limpo = Path(dentro).name
        else:
            nome_limpo = Path(escolha).name

        if not nome_limpo.lower().endswith(".json"):
            nome_limpo += ".json"

        self._carregar_arquivo_categoria(self.pasta_datas / nome_limpo)


    def _carregar_arquivo_categoria(self, caminho: Path):
        # Garante que SEMPRE aponte para um arquivo direto dentro de datas/
        nome_arquivo = Path(str(caminho).replace("\\", "/")).name
        if not nome_arquivo.lower().endswith(".json"):
            nome_arquivo += ".json"

        caminho_seguro = self.pasta_datas / nome_arquivo
        self.arquivo_categoria_atual = caminho_seguro

        if caminho_seguro.exists():
            try:
                conteudo = json.loads(caminho_seguro.read_text(encoding="utf-8"))
                self.cards_categoria_atual = list(conteudo.get("cards", []))
            except Exception as e:
                messagebox.showerror("Erro ao ler JSON", f"{caminho_seguro}\n{e}")
                self.cards_categoria_atual = []
        else:
            self.cards_categoria_atual = []

        self.card_selecionado_idx = 0 if self.cards_categoria_atual else None
        self._render_lista_cards()
        self._preencher_formulario_card()

     #---------------   
    


    def _carregar_arquivo_categoria_por_indice(self, idx):
        cats = self.dados_principais.get("categorias", [])
        if 0 <= idx < len(cats):
            arq_relativo = self._normalizar_arquivo_categoria(
                cats[idx].get("arquivo", "datas/links.json"),
                cats[idx].get("id", f"categoria-{idx + 1}"),
            )
            caminho = self.pasta_projeto / arq_relativo
        else:
            caminho = self.pasta_datas / "links.json"
        self._carregar_arquivo_categoria(caminho)


    def _carregar_arquivo_categoria(self, caminho: Path):
        self.arquivo_categoria_atual = caminho
        if caminho.exists():
            try:
                conteudo = json.loads(caminho.read_text(encoding="utf-8"))
                self.cards_categoria_atual = list(conteudo.get("cards", []))
            except Exception as e:
                messagebox.showerror("Erro ao ler JSON", f"{caminho}\n{e}")
                self.cards_categoria_atual = []
        else:
            self.cards_categoria_atual = []

        self.card_selecionado_idx = 0 if self.cards_categoria_atual else None
        self._render_lista_cards()
        self._preencher_formulario_card()


    def _render_lista_cards(self):
        for w in self.lista_cards_frame.winfo_children():
            w.destroy()

        for idx, card in enumerate(self.cards_categoria_atual):
            titulo = card.get("titulo") or card.get("id") or f"Card {idx + 1}"
            icone = card.get("icone") or ("🖼️" if card.get("cardImagem") else "•")
            ativo = idx == self.card_selecionado_idx
            btn = ctk.CTkButton(
                self.lista_cards_frame,
                text=f"{icone} {titulo}",
                anchor="w",
                fg_color="#2563eb" if ativo else "#272c38",
                hover_color="#1d4ed8" if ativo else "#374151",
                command=lambda i=idx: self._selecionar_card(i),
            )
            btn.pack(fill="x", pady=3)

    def _selecionar_card(self, idx):
        self.card_selecionado_idx = idx
        self._render_lista_cards()
        self._preencher_formulario_card()

    def _preencher_formulario_card(self):
        card = (
            self.cards_categoria_atual[self.card_selecionado_idx]
            if self.card_selecionado_idx is not None
            and 0 <= self.card_selecionado_idx < len(self.cards_categoria_atual)
            else {}
        )

        for chave, widget in self.campos_card.items():
            valor = card.get(chave, "")
            if isinstance(widget, ctk.CTkComboBox):
                widget.set(valor if valor in ["nenhum", "imagem", "video"] else "nenhum")
            elif isinstance(widget, ctk.CTkTextbox):
                widget.delete("1.0", "end")
                widget.insert("1.0", str(valor or ""))
            else:
                widget.delete(0, "end")
                widget.insert(0, str(valor or ""))


    def _aplicar_alteracoes_card(self):
        if self.card_selecionado_idx is None:
            self._novo_card()
            return

        atualizado = {}
        for chave, widget in self.campos_card.items():
            if isinstance(widget, ctk.CTkComboBox):
                atualizado[chave] = widget.get().strip()
            elif isinstance(widget, ctk.CTkTextbox):
                atualizado[chave] = widget.get("1.0", "end").strip()
            else:
                atualizado[chave] = widget.get().strip()

        self.cards_categoria_atual[self.card_selecionado_idx] = atualizado
        self._render_lista_cards()
        self._set_status("Card atualizado na memória (clique em Salvar Todos os JSONs para gravar).")


    def _novo_card(self):
        n = len(self.cards_categoria_atual) + 1
        self.cards_categoria_atual.append({
            "id": f"card-{n}",
            "icone": "✨",
            "cardImagem": "",
            "cardImagemAlt": "",
            "titulo": f"Novo Card {n}",
            "resumo": "Toque para ver detalhes",
            "midiaTipo": "nenhum",
            "midiaUrl": "",
            "descricao": "",
            "botaoTexto": "Acessar",
            "url": "",
        })
        self.card_selecionado_idx = len(self.cards_categoria_atual) - 1
        self._render_lista_cards()
        self._preencher_formulario_card()

    def _duplicar_card(self):
        if self.card_selecionado_idx is None:
            return
        copia = dict(self.cards_categoria_atual[self.card_selecionado_idx])
        copia["id"] = f"{copia.get('id', 'card')}-copia"
        copia["titulo"] = f"{copia.get('titulo', 'Card')} (Cópia)"
        self.cards_categoria_atual.append(copia)
        self.card_selecionado_idx = len(self.cards_categoria_atual) - 1
        self._render_lista_cards()
        self._preencher_formulario_card()

    def _excluir_card(self):
        if self.card_selecionado_idx is None:
            return
        self.cards_categoria_atual.pop(self.card_selecionado_idx)
        if not self.cards_categoria_atual:
            self.card_selecionado_idx = None
        else:
            self.card_selecionado_idx = min(self.card_selecionado_idx, len(self.cards_categoria_atual) - 1)
        self._render_lista_cards()
        self._preencher_formulario_card()

    # ---------------- ABA 3: TEMA ----------------
    def _montar_aba_tema(self):
        scroll = ctk.CTkScrollableFrame(self.aba_tema)
        scroll.pack(fill="both", expand=True, padx=8, pady=8)
        scroll.columnconfigure(1, weight=1)

        ctk.CTkLabel(scroll, text="Cores do Tema", font=("Segoe UI", 14, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", padx=10, pady=(6, 4)
        )

        chaves_cores = [
            "fundoBase", "degrade1", "degrade2", "degrade3",
            "cardBg", "cardBorda", "texto", "textoSecundario", "destaque"
        ]
        self.entradas_cores = {}
        for idx, chave in enumerate(chaves_cores, start=1):
            ctk.CTkLabel(scroll, text=f"{chave}:").grid(row=idx, column=0, sticky="w", padx=10, pady=3)
            ent = ctk.CTkEntry(scroll)
            ent.grid(row=idx, column=1, sticky="ew", padx=10, pady=3)
            self.entradas_cores[chave] = ent

        base_row = len(chaves_cores) + 1
        ctk.CTkLabel(scroll, text="Imagem de Fundo", font=("Segoe UI", 14, "bold")).grid(
            row=base_row, column=0, columnspan=2, sticky="w", padx=10, pady=(14, 4)
        )

        self.var_bg_ativa = tk.BooleanVar(value=False)
        ctk.CTkCheckBox(scroll, text="Ativar imagem de fundo", variable=self.var_bg_ativa).grid(
            row=base_row + 1, column=1, sticky="w", padx=10, pady=4
        )

        self.var_bg_centralizada = tk.BooleanVar(value=True)
        ctk.CTkCheckBox(scroll, text="Centralizada (contain)", variable=self.var_bg_centralizada).grid(
            row=base_row + 2, column=1, sticky="w", padx=10, pady=4
        )

        self.entradas_bg = {}
        for offset, (chave, rotulo) in enumerate([
            ("url", "URL / Caminho da Imagem:"),
            ("blurPx", "Blur (px):"),
            ("opacidade", "Opacidade (0.0 a 1.0):"),
        ], start=3):
            ctk.CTkLabel(scroll, text=rotulo).grid(row=base_row + offset, column=0, sticky="w", padx=10, pady=4)
            ent = ctk.CTkEntry(scroll)
            ent.grid(row=base_row + offset, column=1, sticky="ew", padx=10, pady=4)
            self.entradas_bg[chave] = ent

    def _preencher_tema_ui(self):
        cores = self.tema_dados.get("cores", {})
        for chave, ent in self.entradas_cores.items():
            ent.delete(0, "end")
            ent.insert(0, str(cores.get(chave, "")))

        bg = self.tema_dados.get("fundoImagem", {})
        self.var_bg_ativa.set(bool(bg.get("ativa", False)))
        self.var_bg_centralizada.set(bool(bg.get("centralizada", True)))
        for chave, ent in self.entradas_bg.items():
            ent.delete(0, "end")
            ent.insert(0, str(bg.get(chave, "")))

    def _coletar_tema_ui(self):
        cores = {k: v.get().strip() for k, v in self.entradas_cores.items() if v.get().strip()}
        try:
            blur_val = int(float(self.entradas_bg["blurPx"].get().strip() or 0))
        except ValueError:
            blur_val = 0
        try:
            opac_val = float(self.entradas_bg["opacidade"].get().strip() or 0.25)
        except ValueError:
            opac_val = 0.25

        return {
            "cores": cores,
            "fundoImagem": {
                "ativa": bool(self.var_bg_ativa.get()),
                "url": self.entradas_bg["url"].get().strip(),
                "centralizada": bool(self.var_bg_centralizada.get()),
                "blurPx": blur_val,
                "opacidade": opac_val,
            },
        }

    # ---------------- CARREGAR & SALVAR ----------------
    def _escolher_pasta(self):
        escolhida = filedialog.askdirectory(initialdir=str(self.pasta_projeto))
        if escolhida:
            self.pasta_projeto = Path(escolhida)
            self.pasta_datas = self.pasta_projeto / "datas"
            self.lbl_pasta.configure(text=str(self.pasta_projeto))
            self.carregar_tudo()

    def carregar_tudo(self):
        arq_dados = self.pasta_datas / "dados.json"
        arq_tema = self.pasta_datas / "tema.json"

        if arq_dados.exists():
            self.dados_principais = json.loads(arq_dados.read_text(encoding="utf-8"))
        if arq_tema.exists():
            self.tema_dados = json.loads(arq_tema.read_text(encoding="utf-8"))

        perfil = self.dados_principais.get("perfil", {})
        for chave, ent in self.entradas_perfil.items():
            ent.delete(0, "end")
            ent.insert(0, str(perfil.get(chave, "")))

        self._render_linhas_categorias()
        self._atualizar_seletor_categorias()
        self._preencher_tema_ui()
        self._set_status("JSONs carregados.")

    def _gravar_json_seguro(self, caminho: Path, payload: dict):
        caminho.parent.mkdir(parents=True, exist_ok=True)
        if self.var_backup.get() and caminho.exists():
            shutil.copy2(caminho, caminho.with_suffix(caminho.suffix + ".bak"))
        caminho.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    def salvar_tudo(self):
        try:
            self.dados_principais["perfil"] = {
                k: v.get().strip() for k, v in self.entradas_perfil.items()
            }
            self.dados_principais["categorias"] = self._coletar_categorias_ui()
            if "cards" not in self.dados_principais:
                self.dados_principais["cards"] = []

            self._gravar_json_seguro(self.pasta_datas / "dados.json", self.dados_principais)
            self._gravar_json_seguro(self.pasta_datas / "tema.json", self._coletar_tema_ui())

            if self.arquivo_categoria_atual is not None:
                self._gravar_json_seguro(
                    self.arquivo_categoria_atual,
                    {"cards": self.cards_categoria_atual},
                )

            self._set_status("Salvo com sucesso!")
            messagebox.showinfo("Salvo", "Todos os arquivos JSON foram salvos com sucesso.")
        except Exception as e:
            messagebox.showerror("Erro ao salvar", str(e))

    def _set_status(self, msg: str):
        self.lbl_status.configure(text=msg)


if __name__ == "__main__":
    pasta_inicial = Path(__file__).resolve().parent
    app = EditorProjetoJSON(pasta_inicial)
    app.mainloop()
    print( pasta_inicial )
    