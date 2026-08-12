const { createClient } = require('@supabase/supabase-js');
const fs = require('fs');

const supabaseUrl = 'https://hozlzhuddmsmohdjmkhn.supabase.co';
const supabaseKey = 'sb_publishable_TskYQW4OmACoN1lEm458jQ_yVKDSChI';
const supabase = createClient(supabaseUrl, supabaseKey);

async function migrarHistorico() {
  console.log("Iniciando migração do histórico de orçamentos...");
  
  const rawData = fs.readFileSync('../export_historico.json', 'utf-8');
  const db = JSON.parse(rawData);
  
  console.log(`Encontrados ${db.historico.length} orçamentos e ${db.itens.length} itens.`);

  for (const orc of db.historico) {
    const oldId = orc.id;
    
    // Inserir histórico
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
      console.error(`Erro ao inserir orçamento ${oldId}:`, errOrc.message);
      continue;
    }
    
    const newId = newOrc.id;
    
    // Filtrar itens relacionados
    const itensRelacionados = db.itens.filter(item => item.orcamento_id === oldId);
    
    if (itensRelacionados.length > 0) {
      const itensLimpos = itensRelacionados.map(item => ({
        orcamento_id: newId, // Usando o novo ID gerado na nuvem!
        descricao: item.descricao,
        tipo: item.tipo,
        quantidade: item.quantidade,
        valor_unitario: item.valor_unitario,
        valor_total: item.valor_total
      }));
      
      const { error: errItens } = await supabase.from('itens_orcamento').insert(itensLimpos);
      if (errItens) {
        console.error(`Erro ao inserir itens do orçamento ${oldId}:`, errItens.message);
      } else {
        console.log(`✅ Orçamento '${orc.origem_arquivo}' migrado com ${itensLimpos.length} itens.`);
      }
    } else {
      console.log(`✅ Orçamento '${orc.origem_arquivo}' migrado (sem itens associados).`);
    }
  }
  
  console.log("🎉 Todo o histórico foi migrado para a nuvem!");
}

migrarHistorico();
