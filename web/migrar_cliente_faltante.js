const { createClient } = require('@supabase/supabase-js');
const fs = require('fs');

const supabaseUrl = 'https://hozlzhuddmsmohdjmkhn.supabase.co';
const supabaseKey = 'sb_publishable_TskYQW4OmACoN1lEm458jQ_yVKDSChI';
const supabase = createClient(supabaseUrl, supabaseKey);

async function migrarClienteFaltante() {
  const rawData = fs.readFileSync('../export_cliente_faltante.json', 'utf-8');
  const db = JSON.parse(rawData);
  
  if (!db.clientes || db.clientes.length === 0) {
    console.log("Nenhum cliente encontrado no JSON.");
    return;
  }
  
  const cliente = db.clientes[0];
  
  const { data, error } = await supabase.from('clientes').insert({
    nome: cliente.nome,
    telefone: cliente.telefone,
    endereco: cliente.endereco,
    email: cliente.email,
    cpf_cnpj: cliente.cpf_cnpj,
    cep: cliente.cep,
    bairro: cliente.bairro,
    cidade: cliente.cidade,
    estado: cliente.estado
  });
  
  if (error) {
    console.error(`Erro ao inserir cliente faltante:`, error.message);
  } else {
    console.log(`✅ Ficha do cliente '${cliente.nome}' inserida com sucesso no Supabase!`);
  }
}

migrarClienteFaltante();
