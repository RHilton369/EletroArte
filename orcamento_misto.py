class OrcamentoAtual:
    """
    Classe limpa contendo o estado de um Orçamento.
    Acumula itens digitados, calcula subtotais dinamicamente.
    """

    def __init__(self):
        self.itens = []
        self.total_servicos = 0.0
        self.total_produtos = 0.0

    def adicionar_item(self, descricao: str, tipo: str, quantidade: float, valor_unitario: float) -> dict:
        """Adiciona item na cesta de orçamentos e recalcula caixa com validação."""
        try:
            quantidade = float(quantidade)
            valor_unitario = float(valor_unitario)
        except (ValueError, TypeError):
            quantidade = 0.0
            valor_unitario = 0.0

        valor_total = round(quantidade * valor_unitario, 2)
        tipo_str = str(tipo)
            
        item = {
            "descricao": descricao,
            "tipo": tipo_str,
            "quantidade": quantidade,
            "valor_unitario": valor_unitario,
            "valor_total": valor_total
        }
        self.itens.append(item)
        self._recalcular_totais()
        return item

    def inserir_item(self, posicao: int, descricao: str, tipo: str, quantidade: float, valor_unitario: float) -> dict:
        """Insere item em posição específica da lista, preservando ordem visual dos ambientes."""
        try:
            quantidade = float(quantidade)
            valor_unitario = float(valor_unitario)
        except (ValueError, TypeError):
            quantidade = 0.0
            valor_unitario = 0.0

        valor_total = round(quantidade * valor_unitario, 2)
        tipo_str = str(tipo)

        item = {
            "descricao": descricao,
            "tipo": tipo_str,
            "quantidade": quantidade,
            "valor_unitario": valor_unitario,
            "valor_total": valor_total
        }
        # Garante que a posição está dentro do intervalo válido
        posicao = max(0, min(posicao, len(self.itens)))
        self.itens.insert(posicao, item)
        self._recalcular_totais()
        return item

    def remover_item(self, idx: int):
        """Nova função para apagar um item específico da memória e refazer fundos."""
        if 0 <= idx < len(self.itens):
            self.itens.pop(idx)
            self._recalcular_totais()

    def _recalcular_totais(self):
        """Rotina limpa que zera as carteiras e faz o balanço de toda a Cesta do início."""
        self.total_servicos = 0.0
        self.total_produtos = 0.0
        for it in self.itens:
            tipo = str(it["tipo"]).upper()
            if "SERVIÇO" in tipo or "SERVI" in tipo:
                self.total_servicos += it["valor_total"]
            else:
                self.total_produtos += it["valor_total"]

    def carregar_lista_externa(self, lista_banco: list):
        """Função para reidratar os dados vindos do SQLite de volta neste Orçamento atual"""
        self.limpar()
        self.itens = lista_banco
        self._recalcular_totais()

    def obter_resumo(self, desconto: float = 0.0, acrescimo: float = 0.0) -> dict:
        total_geral = self.total_servicos + self.total_produtos
        liq = total_geral - desconto + acrescimo
        return {
            "total_mao_de_obra": round(self.total_servicos, 2),
            "total_materiais": round(self.total_produtos, 2),
            "subtotal": round(total_geral, 2),
            "desconto": round(desconto, 2),
            "acrescimo": round(acrescimo, 2),
            "total_geral": round(liq, 2),
            "detalhes": {
                "quantidade_itens": len(self.itens)
            }
        }

    def limpar(self):
        self.itens = []
        self.total_servicos = 0.0
        self.total_produtos = 0.0
