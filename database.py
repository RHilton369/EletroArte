import sqlite3
import os
import sys
from datetime import datetime
from typing import List, Dict, Any, Optional
from logger_utils import logger

class BancoDadosOrcamento:
    def __init__(self, db_nome: str = "orcamentos.db"):
        """Inicializa o banco de dados com caminhos dinâmicos para portabilidade total."""
        if getattr(sys, 'frozen', False):
            self.diretorio_base = os.path.dirname(sys.executable)
        else:
            self.diretorio_base = os.path.dirname(os.path.abspath(__file__))
            
        self.caminho_banco = os.path.join(self.diretorio_base, db_nome)
        self._criar_tabelas()

    def conectar(self) -> sqlite3.Connection:
        """Retorna uma conexão configurada com factory de linhas para acesso semântico."""
        try:
            conn = sqlite3.connect(self.caminho_banco)
            conn.row_factory = sqlite3.Row
            return conn
        except sqlite3.Error as e:
            logger.error(f"Falha crítica ao conectar ao banco de dados: {e}")
            raise

    def _criar_tabelas(self) -> None:
        """Inicializa o esquema do banco de dados e aplica migrações de coluna necessárias."""
        schemas = [
            "CREATE TABLE IF NOT EXISTS historico_orcamentos (id INTEGER PRIMARY KEY AUTOINCREMENT, data_registro TEXT NOT NULL, origem_arquivo TEXT, total_mao_de_obra REAL, total_material REAL, total_geral REAL, valor_desconto REAL, valor_acrescimo REAL)",
            "CREATE TABLE IF NOT EXISTS itens_orcamento (id INTEGER PRIMARY KEY AUTOINCREMENT, orcamento_id INTEGER, descricao TEXT, tipo TEXT, quantidade REAL, valor_unitario REAL, valor_total REAL, FOREIGN KEY(orcamento_id) REFERENCES historico_orcamentos(id))",
            "CREATE TABLE IF NOT EXISTS catalogo_itens (id INTEGER PRIMARY KEY AUTOINCREMENT, descricao TEXT, tipo TEXT, valor_unitario REAL)",
            "CREATE TABLE IF NOT EXISTS clientes (id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT NOT NULL, telefone TEXT, endereco TEXT, email TEXT, cpf_cnpj TEXT, cep TEXT, bairro TEXT, cidade TEXT, estado TEXT)",
            "CREATE TABLE IF NOT EXISTS empresa_config (id INTEGER PRIMARY KEY, nome TEXT, cnpj TEXT, end_linha1 TEXT, end_linha2 TEXT, telefone TEXT, email TEXT)"
        ]
        
        try:
            with self.conectar() as conn:
                cursor = conn.cursor()
                for q in schemas:
                    cursor.execute(q)
                
                # Migrações seguras de colunas (Fail-fast controlado)
                colunas_clientes = ["email", "cpf_cnpj", "cep", "bairro", "cidade", "estado"]
                for col in colunas_clientes:
                    try: cursor.execute(f"ALTER TABLE clientes ADD COLUMN {col} TEXT")
                    except sqlite3.OperationalError: pass # Coluna já existe
                
                colunas_hist = ["valor_desconto", "valor_acrescimo"]
                for col in colunas_hist:
                    try: cursor.execute(f"ALTER TABLE historico_orcamentos ADD COLUMN {col} REAL")
                    except sqlite3.OperationalError: pass # Coluna já existe
                    
                conn.commit()
        except sqlite3.Error as e:
            logger.error(f"Erro ao inicializar ou migrar tabelas: {e}")

    def pesquisar_catalogo(self, termo: str) -> List[Dict[str, Any]]:
        """Busca itens no catálogo com suporte a múltiplos termos (AND logic)."""
        termo = termo.lower().strip()
        if not termo: return []
        
        palavras = termo.split()
        todos = self.obter_catalogo_completo()
        
        # Filtro em memória para garantir consistência com acentuação e termos múltiplos
        resultados = [
            reg for reg in todos 
            if all(p in reg['descricao'].lower() for p in palavras)
        ]
        return resultados[:20]

    def obter_catalogo_completo(self) -> List[Dict[str, Any]]:
        """Retorna todos os itens do catálogo ordenados por descrição."""
        try:
            with self.conectar() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, descricao, tipo, valor_unitario FROM catalogo_itens ORDER BY descricao ASC")
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Erro ao obter catálogo completo: {e}")
            return []
        
    def salvar_item_catalogo(self, desc: str, tipo: str, valor: float, id_edicao: Optional[int] = None) -> bool:
        """Salva ou atualiza um item no catálogo mestre de forma atômica."""
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("BEGIN TRANSACTION")
            if id_edicao:
                cursor.execute("UPDATE catalogo_itens SET descricao=?, tipo=?, valor_unitario=? WHERE id=?", (desc, tipo, valor, id_edicao))
            else:
                cursor.execute("INSERT INTO catalogo_itens (descricao, tipo, valor_unitario) VALUES (?, ?, ?)", (desc, tipo, valor))
            conn.commit()
            return True
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"FALHA NA TRANSAÇÃO AO SALVAR ITEM NO CATÁLOGO: {e}")
            return False
        finally:
            conn.close()

    def excluir_item_catalogo(self, id_bd: int) -> bool:
        """Remove permanentemente um item do catálogo de forma atômica."""
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("BEGIN TRANSACTION")
            cursor.execute("DELETE FROM catalogo_itens WHERE id=?", (id_bd,))
            conn.commit()
            return True
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"FALHA NA TRANSAÇÃO AO EXCLUIR ITEM DO CATÁLOGO (ID {id_bd}): {e}")
            return False
        finally:
            conn.close()

    def salvar_cliente(self, dados: Dict[str, Any]) -> bool:
        """Gerencia o cadastro/edição de clientes com transação interativa."""
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("BEGIN TRANSACTION")
            if dados.get('id'):
                cursor.execute("""
                    UPDATE clientes SET nome=?, telefone=?, endereco=?, email=?, cpf_cnpj=?, cep=?, bairro=?, cidade=?, estado=?
                    WHERE id=?
                """, (dados.get('nome'), dados.get('telefone'), dados.get('endereco'), dados.get('email'), 
                      dados.get('cpf_cnpj'), dados.get('cep'), dados.get('bairro'), dados.get('cidade'), 
                      dados.get('estado'), dados.get('id')))
            else:
                cursor.execute("""
                    INSERT INTO clientes (nome, telefone, endereco, email, cpf_cnpj, cep, bairro, cidade, estado) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (dados.get('nome'), dados.get('telefone'), dados.get('endereco'), dados.get('email'), 
                      dados.get('cpf_cnpj'), dados.get('cep'), dados.get('bairro'), dados.get('cidade'), 
                      dados.get('estado')))
            conn.commit()
            return True
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"FALHA NA TRANSAÇÃO AO SALVAR FICHA DO CLIENTE: {e}")
            return False
        finally:
            conn.close()

    def obter_clientes(self) -> List[Dict[str, Any]]:
        """Retorna a lista completa de clientes cadastrados."""
        try:
            with self.conectar() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM clientes ORDER BY nome ASC")
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Erro ao obter lista de clientes: {e}")
            return []

    def obter_cliente_por_nome(self, nome: str) -> Optional[Dict[str, Any]]:
        """Busca um cliente específico pelo nome exato."""
        try:
            with self.conectar() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM clientes WHERE nome = ?", (nome,))
                row = cursor.fetchone()
                return dict(row) if row else None
        except sqlite3.Error as e:
            logger.error(f"Erro ao buscar cliente por nome ({nome}): {e}")
            return None

    def excluir_cliente(self, f_id: int) -> bool:
        """Remove permanentemente um cliente do cadastro de forma atômica."""
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("BEGIN TRANSACTION")
            cursor.execute("DELETE FROM clientes WHERE id=?", (f_id,))
            conn.commit()
            return True
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"FALHA NA TRANSAÇÃO AO EXCLUIR CLIENTE (ID {f_id}): {e}")
            return False
        finally:
            conn.close()

    def obter_dados_empresa(self) -> Dict[str, Any]:
        """Recupera as configurações da empresa para cabeçalhos de PDF."""
        try:
            with self.conectar() as conn:
                row = conn.execute("SELECT nome, cnpj, end_linha1, end_linha2, telefone, email FROM empresa_config WHERE id=1").fetchone()
                return dict(row) if row else {}
        except sqlite3.Error as e:
            logger.error(f"Erro ao obter dados da empresa: {e}")
            return {}
        
    def salvar_dados_empresa(self, dados: Dict[str, Any]) -> bool:
        """Atualiza os dados da empresa (ID único 1) de forma atômica."""
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("BEGIN TRANSACTION")
            cursor.execute("INSERT OR REPLACE INTO empresa_config (id, nome, cnpj, end_linha1, end_linha2, telefone, email) VALUES (1, ?, ?, ?, ?, ?, ?)",
                (dados.get('nome',''), dados.get('cnpj',''), dados.get('end_linha1',''), dados.get('end_linha2',''), dados.get('telefone',''), dados.get('email','')))
            conn.commit()
            return True
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"FALHA NA TRANSAÇÃO AO SALVAR CONFIGURAÇÕES DA EMPRESA: {e}")
            return False
        finally:
            conn.close()

    def salvar_orcamento(self, origem_arquivo: str, mao_de_obra: float, material: float, total: float, 
                        itens: List[Dict[str, Any]] = None, id_edicao: Optional[int] = None, 
                        desconto: float = 0.0, acrescimo: float = 0.0) -> Optional[int]:
        """
        Salva ou atualiza um orçamento completo usando TRANSAÇÃO INTERATIVA.
        Garante que itens e mestre sejam gravados de forma atômica.
        """
        data_atual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("BEGIN TRANSACTION")
            
            if id_edicao:
                cursor.execute("""
                    UPDATE historico_orcamentos 
                    SET origem_arquivo=?, total_mao_de_obra=?, total_material=?, total_geral=?, valor_desconto=?, valor_acrescimo=?, data_registro=? 
                    WHERE id=?
                """, (origem_arquivo, mao_de_obra, material, total, desconto, acrescimo, data_atual, id_edicao))
                orcamento_id = id_edicao
                cursor.execute("DELETE FROM itens_orcamento WHERE orcamento_id = ?", (orcamento_id,))
            else:
                cursor.execute("""
                    INSERT INTO historico_orcamentos (data_registro, origem_arquivo, total_mao_de_obra, total_material, total_geral, valor_desconto, valor_acrescimo) 
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (data_atual, origem_arquivo, mao_de_obra, material, total, desconto, acrescimo))
                orcamento_id = cursor.lastrowid
            
            if itens:
                for item in itens:
                    cursor.execute("""
                        INSERT INTO itens_orcamento (orcamento_id, descricao, tipo, quantidade, valor_unitario, valor_total) 
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (orcamento_id, item.get("descricao", ""), item.get("tipo", ""), 
                          item.get("quantidade", 0), item.get("valor_unitario", 0), item.get("valor_total", 0)))
            
            conn.commit()
            logger.info(f"Orçamento {orcamento_id} gravado com sucesso.")
            return orcamento_id
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"FALHA NA TRANSAÇÃO DE ORÇAMENTO: {e}")
            return None
        finally:
            conn.close()

    def obter_historico(self) -> List[Dict[str, Any]]:
        """Retorna o histórico resumido de orçamentos salvos."""
        try:
            with self.conectar() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, data_registro as data, origem_arquivo as arquivo, total_geral as total, valor_desconto as desconto, valor_acrescimo as acrescimo FROM historico_orcamentos ORDER BY id DESC")
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Erro ao obter histórico de orçamentos: {e}")
            return []
        
    def deletar_orcamento(self, orcamento_id: int) -> bool:
        """Exclui um orçamento e seus itens relacionados (Cascade manual)."""
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("BEGIN TRANSACTION")
            cursor.execute("DELETE FROM itens_orcamento WHERE orcamento_id = ?", (orcamento_id,))
            cursor.execute("DELETE FROM historico_orcamentos WHERE id = ?", (orcamento_id,))
            conn.commit()
            return True
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"Erro ao deletar orçamento {orcamento_id}: {e}")
            return False
        finally:
            conn.close()

    def obter_itens_do_orcamento(self, orcamento_id: int) -> List[Dict[str, Any]]:
        """Recupera todos os itens que compõem um orçamento específico."""
        try:
            with self.conectar() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT descricao, tipo, quantidade, valor_unitario, valor_total FROM itens_orcamento WHERE orcamento_id = ?", (orcamento_id,))
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Erro ao obter itens do orçamento {orcamento_id}: {e}")
            return []
