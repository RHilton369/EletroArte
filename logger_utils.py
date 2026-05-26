import logging
import json
import os
import sys
from datetime import datetime
from typing import Any

class JsonFormatter(logging.Formatter):
    """Formatador personalizado para gerar logs em formato JSON estruturado."""
    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "module": record.module,
            "message": record.getMessage(),
        }
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Adiciona metadados extras se houver (Trace ID futuro)
        if hasattr(record, "extra_info"):
            log_data["extra"] = record.extra_info
            
        return json.dumps(log_data, ensure_ascii=False)

def setup_logger(name: str = "EletroArte") -> logging.Logger:
    """Configura e retorna um logger estruturado para o sistema."""
    logger = logging.getLogger(name)
    
    if logger.handlers:
        return logger
        
    logger.setLevel(logging.DEBUG)
    
    # Determina o caminho do log para portabilidade
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    
    log_file = os.path.join(base_dir, "error.log")
    
    # Handler para arquivo (JSON)
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(JsonFormatter())
    
    # Handler para console (Legível para dev)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG)
    console_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(console_formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

# Instância global para reuso rápido
logger = setup_logger()
