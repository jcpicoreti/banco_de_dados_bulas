"""
Configurações do sistema de scraping de medicamentos
"""

import os
from pathlib import Path

# Diretórios
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / 'data'
LOGS_DIR = BASE_DIR / 'logs'
PDFS_DIR = DATA_DIR / 'pdfs'

# Criar diretórios se não existirem
for dir_path in [DATA_DIR, LOGS_DIR, PDFS_DIR]:
    dir_path.mkdir(exist_ok=True)

# Banco de dados
DATABASE_PATH = DATA_DIR / 'medicamentos.db'

# URLs da ANVISA
ANVISA_URLS = {
    'bulario_base': 'https://consultas.anvisa.gov.br',
    'bulario_api': 'https://consultas.anvisa.gov.br/api/consulta/bulario',
    'medicamentos_registrados': 'https://dados.gov.br/dados/conjuntos-dados/medicamentos-registrados-no-brasil'
}

# Configurações de scraping
SCRAPING_CONFIG = {
    'delay_between_requests': 2,  # segundos entre requisições
    'max_retries': 3,
    'timeout': 30,
    'batch_size': 10,  # número de medicamentos por lote
    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

# Configurações do banco de dados
DB_CONFIG = {
    'pool_size': 5,
    'max_overflow': 10,
    'pool_timeout': 30
}

# Logging
LOG_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': LOGS_DIR / 'scraper.log'
}

# Lista de medicamentos prioritários para coleta inicial
MEDICAMENTOS_PRIORITARIOS = [
    'Dipirona', 'Paracetamol', 'Ibuprofeno', 'Aspirina', 'Dorflex',
    'Buscopan', 'Omeprazol', 'Ranitidina', 'Amoxicilina', 'Azitromicina',
    'Cefalexina', 'Diclofenaco', 'Nimesulida', 'Losartana', 'Enalapril',
    'Metformina', 'Insulina', 'Sinvastatina', 'Atorvastatina', 'Rivotril',
    'Lexotan', 'Frontal', 'Luftal', 'Simeticona', 'Neosaldina'
]

# Campos obrigatórios na extração de dados
CAMPOS_OBRIGATORIOS = {
    'medicamento': ['nome_comercial', 'denominacao_generica', 'registro_anvisa'],
    'bula': ['indicacoes', 'contraindicacoes', 'posologia', 'reacoes_adversas']
}

# Regex patterns para extração de informações das bulas
PATTERNS_BULA = {
    'registro_anvisa': r'M\.S\.\s*(\d[.\d]+)',
    'principio_ativo': r'(?:Princípio ativo|Substância ativa)[:\s]*(.*?)(?:\n|$)',
    'concentracao': r'(\d+(?:[.,]\d+)?\s*(?:mg|g|ml|UI|mcg|%))',
    'laboratorio': r'(?:Fabricado por|Registrado por)[:\s]*(.*?)(?:\n|$)',
    'indicacoes': r'(?:INDICAÇÕES|Para que serve)[:\s]*(.*?)(?:CONTRAINDICAÇÕES|$)',
    'contraindicacoes': r'(?:CONTRAINDICAÇÕES|Quando não devo usar)[:\s]*(.*?)(?:ADVERTÊNCIAS|$)',
    'posologia': r'(?:POSOLOGIA|Como usar)[:\s]*(.*?)(?:REAÇÕES ADVERSAS|$)',
    'reacoes_adversas': r'(?:REAÇÕES ADVERSAS|Efeitos colaterais)[:\s]*(.*?)(?:SUPERDOSE|$)'
}
