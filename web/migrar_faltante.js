const { createClient } = require('@supabase/supabase-js');
const fs = require('fs');

const supabaseUrl = 'https://hozlzhuddmsmohdjmkhn.supabase.co';
const supabaseKey = 'sb_publishable_TskYQW4OmACoN1lEm458jQ_yVKDSChI';
const supabase = createClient(supabaseUrl, supabaseKey);

async function migrarFaltante() {
  const rawData = fs.readFileSync('../export_missing.json', 'utf-8');
  const db = JSON.parse(rawData);
  
  if (db.historico.length === 0) {
    console.log("Nenhum orçamento encontrado no JSON.");
    return;
  }
  
  const orc = db.historico[0];
  const oldId = orc.id;
  
  const { data: newOrc, error: errOrc } = await supabase.from('historico_orcamentos').insert({
    data_registro: orc.data_registro,
    origem_arquivo: orc.origem_arquivo,
    total_mao_de_obra: orc.total_mao_de_obra,
    total_material: orc.total_material,
    total_geral: orc.total_geral,
    valor_desconto: orc.valor_desconto,
    valor_acrescimo: orc.valor_acrescimo
  }).select().single();
  
  if (errOrc) {
    console.error(`Erro ao inserir orçamento faltante:`, errOrc.message);
    return;
  }
  
  const newId = newOrc.id;
  
  if (db.itens && db.itens.length > 0) {
    const itensLimpos = db.itens.map(item => ({
      orcamento_id: newId,
      descricao: item.descricao,
      tipo: item.tipo,
      quantidade: item.quantidade,
      valor_unitario: item.valor_unitario,
      valor_total: item.valor_total
    }));
    
    const { error: errItens } = await supabase.from('itens_orcamento').insert(itensLimpos);
    if (errItens) {
      console.error(`Erro ao inserir itens:`, errItens.message);
    } else {
      console.log(`✅ Orçamento '${orc.origem_arquivo}' inserido com ${itensLimpos.length} itens!`);
    }
  } else {
    console.log(`✅ Orçamento '${orc.origem_arquivo}' inserido (sem itens).`);
  }
}

migrarFaltante();
