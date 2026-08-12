const { createClient } = require('@supabase/supabase-js');
const supabase = createClient('https://hozlzhuddmsmohdjmkhn.supabase.co', 'sb_publishable_TskYQW4OmACoN1lEm458jQ_yVKDSChI');

async function run() {
  const { data: itensOrcamento, error: err1 } = await supabase.from('itens_orcamento').select('*');
  const { data: catalogoItens, error: err2 } = await supabase.from('catalogo_itens').select('*');
  
  const descCat = catalogoItens.map(c => c.descricao.trim().toLowerCase());
  const missing = itensOrcamento.filter(i => !descCat.includes(i.descricao.trim().toLowerCase()));
  
  // unique missing items
  const uniqueMissing = [];
  missing.forEach(i => {
    if (!uniqueMissing.find(u => u.descricao.trim().toLowerCase() === i.descricao.trim().toLowerCase())) {
      uniqueMissing.push(i);
    }
  });

  console.log(`Found ${uniqueMissing.length} unique items from orcamentos missing in catalogo`);
  console.log(uniqueMissing.map(u => ({ descricao: u.descricao, tipo: u.tipo, valor_unitario: u.valor_unitario })));
}
run();
