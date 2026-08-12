const { createClient } = require('@supabase/supabase-js');
const supabase = createClient('https://hozlzhuddmsmohdjmkhn.supabase.co', 'sb_publishable_TskYQW4OmACoN1lEm458jQ_yVKDSChI');

async function fix() {
  console.log("Analisando itens faltantes no catálogo do Supabase...");
  const { data: itensOrcamento, error: err1 } = await supabase.from('itens_orcamento').select('*');
  const { data: catalogoItens, error: err2 } = await supabase.from('catalogo_itens').select('*');
  
  const descCat = catalogoItens.map(c => c.descricao.trim().toLowerCase());
  const missing = itensOrcamento.filter(i => !descCat.includes(i.descricao.trim().toLowerCase()));
  
  const uniqueMissing = [];
  missing.forEach(i => {
    if (!uniqueMissing.find(u => u.descricao.trim().toLowerCase() === i.descricao.trim().toLowerCase())) {
      uniqueMissing.push({
        descricao: i.descricao,
        tipo: i.tipo,
        valor_unitario: i.valor_unitario || 0
      });
    }
  });

  if (uniqueMissing.length > 0) {
    console.log(`Inserindo ${uniqueMissing.length} itens no catálogo...`);
    const { data, error } = await supabase.from('catalogo_itens').insert(uniqueMissing);
    if (error) {
      console.error("Erro ao inserir:", error);
    } else {
      console.log("✅ Itens inseridos com sucesso no catálogo!");
    }
  } else {
    console.log("✅ Nenhum item faltando.");
  }
}
fix();
