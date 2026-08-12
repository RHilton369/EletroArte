const { Client } = require('pg');
const fs = require('fs');
const path = require('path');

async function run() {
  const password = encodeURIComponent('@369AWZ#dfx7');
  const connectionString = `postgresql://postgres:${password}@db.hozlzhuddmsmohdjmkhn.supabase.co:5432/postgres`;
  
  console.log("Conectando em:", `db.hozlzhuddmsmohdjmkhn.supabase.co:5432`);
  
  const client = new Client({
    connectionString,
    connectionTimeoutMillis: 10000,
  });
  
  try {
    await client.connect();
    console.log("✅ Conectado ao banco de dados com sucesso!");
    
    const schemaPath = path.join(__dirname, '..', 'supabase', 'schema.sql');
    const schema = fs.readFileSync(schemaPath, 'utf8');
    
    console.log("Executando schema.sql...");
    await client.query(schema);
    console.log("✅ Tabelas criadas com sucesso!");
    
  } catch (err) {
    console.error("❌ Erro ao conectar/executar:", err.message);
  } finally {
    await client.end();
  }
}

run();
