const { createClient } = require('@supabase/supabase-js');
const fs = require('fs');

const supabaseUrl = 'https://hozlzhuddmsmohdjmkhn.supabase.co';
const supabaseKey = 'sb_publishable_TskYQW4OmACoN1lEm458jQ_yVKDSChI';
const supabase = createClient(supabaseUrl, supabaseKey);

async function migrar() {
  console.log("Iniciando migração dos dados locais para o Supabase na nuvem...");
  
  const rawData = fs.readFileSync('../export_db.json', 'utf-8');
  const db = JSON.parse(rawData);
  
  console.log(`Encontrados ${db.catalogo.length} itens do catálogo e ${db.clientes.length} clientes para importar.`);
  
  // 1. Inserir Clientes
  if (db.clientes && db.clientes.length > 0) {
    const clientesLimpos = db.clientes.map(c => ({
      nome: c.nome,
      telefone: c.telefone,
      endereco: c.endereco,
      email: c.email,
      cpf_cnpj: c.cpf_cnpj
    }));
    
    console.log("Enviando clientes...");
    const { error: errCli } = await supabase.from('clientes').insert(clientesLimpos);
    if (errCli) console.error("Erro nos clientes:", errCli.message);
    else console.log("✅ Clientes migrados com sucesso!");
  }
  
  // 2. Inserir Catálogo (em lotes para não sobrecarregar a API)
  if (db.catalogo && db.catalogo.length > 0) {
    const catalogoLimpo = db.catalogo.map(item => ({
      descricao: item.descricao,
      tipo: item.tipo,
      valor_unitario: item.valor_unitario
    }));
    
    console.log("Enviando catálogo...");
    const chunkSize = 100;
    for (let i = 0; i < catalogoLimpo.length; i += chunkSize) {
      const lote = catalogoLimpo.slice(i, i + chunkSize);
      const { error: errCat } = await supabase.from('catalogo_itens').insert(lote);
      if (errCat) {
        console.error(`Erro no lote ${i} do catálogo:`, errCat.message);
      } else {
        console.log(`✅ Lote de ${lote.length} itens do catálogo inserido.`);
      }
    }
    console.log("✅ Catálogo migrado com sucesso!");
  }
  
  // 3. Inserir Empresa Config
  if (db.empresa && db.empresa.length > 0) {
    const emp = db.empresa[0];
    const { error: errEmp } = await supabase.from('empresa_config').upsert({
      id: 1,
      nome: emp.nome,
      cnpj: emp.cnpj,
      end_linha1: emp.end_linha1,
      end_linha2: emp.end_linha2,
      telefone: emp.telefone,
      email: emp.email
    });
    if (errEmp) console.error("Erro na empresa:", errEmp.message);
    else console.log("✅ Dados da empresa migrados com sucesso!");
  }
  
  console.log("🎉 Mandei tudo para o banco online!");
}

migrar();
