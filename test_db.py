from database import BancoDadosOrcamento

db = BancoDadosOrcamento()

# Testando catálogo
catalogo = db.obter_catalogo_completo()
print(f"Itens no catálogo: {len(catalogo)}")
if len(catalogo) > 0:
    print(f"Primeiro item: {catalogo[0]['descricao']} - R$ {catalogo[0]['valor_unitario']}")

# Testando histórico
historico = db.obter_historico()
print(f"Orcamentos no histórico: {len(historico)}")
if len(historico) > 0:
    print(f"Primeiro historico: {historico[0]}")
