-- ============================================
-- EletroArte — Schema PostgreSQL (Supabase)
-- Executar no SQL Editor do Supabase Dashboard
-- ============================================

-- 1. CLIENTES (CRM)
CREATE TABLE IF NOT EXISTS clientes (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome TEXT NOT NULL,
    telefone TEXT,
    endereco TEXT,
    email TEXT,
    cpf_cnpj TEXT,
    cep TEXT,
    bairro TEXT,
    cidade TEXT,
    estado TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 2. CATÁLOGO DE ITENS (Tabela de Preços)
CREATE TABLE IF NOT EXISTS catalogo_itens (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    descricao TEXT NOT NULL,
    tipo TEXT NOT NULL,
    valor_unitario NUMERIC(12, 2) NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 3. HISTÓRICO DE ORÇAMENTOS (Mestre)
CREATE TABLE IF NOT EXISTS historico_orcamentos (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    data_registro TIMESTAMPTZ DEFAULT NOW(),
    origem_arquivo TEXT,
    total_mao_de_obra NUMERIC(12, 2) DEFAULT 0,
    total_material NUMERIC(12, 2) DEFAULT 0,
    total_geral NUMERIC(12, 2) DEFAULT 0,
    valor_desconto NUMERIC(12, 2) DEFAULT 0,
    valor_acrescimo NUMERIC(12, 2) DEFAULT 0
);

-- 4. ITENS DO ORÇAMENTO (Detalhe — FK com CASCADE)
CREATE TABLE IF NOT EXISTS itens_orcamento (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    orcamento_id BIGINT NOT NULL REFERENCES historico_orcamentos(id) ON DELETE CASCADE,
    descricao TEXT,
    tipo TEXT,
    quantidade NUMERIC(10, 2) DEFAULT 0,
    valor_unitario NUMERIC(12, 2) DEFAULT 0,
    valor_total NUMERIC(12, 2) DEFAULT 0
);

-- 5. CONFIGURAÇÕES DA EMPRESA (Singleton — ID fixo 1)
CREATE TABLE IF NOT EXISTS empresa_config (
    id BIGINT PRIMARY KEY DEFAULT 1,
    nome TEXT,
    cnpj TEXT,
    end_linha1 TEXT,
    end_linha2 TEXT,
    telefone TEXT,
    email TEXT,
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT empresa_config_singleton CHECK (id = 1)
);

-- Insere registro padrão da empresa se não existir
INSERT INTO empresa_config (id) VALUES (1) ON CONFLICT (id) DO NOTHING;

-- ============================================
-- ÍNDICES PARA PERFORMANCE
-- ============================================

CREATE INDEX IF NOT EXISTS idx_catalogo_descricao ON catalogo_itens USING GIN (to_tsvector('portuguese', descricao));
CREATE INDEX IF NOT EXISTS idx_clientes_nome ON clientes (nome);
CREATE INDEX IF NOT EXISTS idx_itens_orcamento_id ON itens_orcamento (orcamento_id);
CREATE INDEX IF NOT EXISTS idx_historico_data ON historico_orcamentos (data_registro DESC);

-- ============================================
-- ROW LEVEL SECURITY (Permissivo — Single User)
-- ============================================

ALTER TABLE clientes ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalogo_itens ENABLE ROW LEVEL SECURITY;
ALTER TABLE historico_orcamentos ENABLE ROW LEVEL SECURITY;
ALTER TABLE itens_orcamento ENABLE ROW LEVEL SECURITY;
ALTER TABLE empresa_config ENABLE ROW LEVEL SECURITY;

-- Policies permissivas para acesso anônimo (sem autenticação por enquanto)
CREATE POLICY "Acesso público clientes" ON clientes FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Acesso público catálogo" ON catalogo_itens FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Acesso público orçamentos" ON historico_orcamentos FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Acesso público itens orçamento" ON itens_orcamento FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Acesso público empresa config" ON empresa_config FOR ALL USING (true) WITH CHECK (true);
