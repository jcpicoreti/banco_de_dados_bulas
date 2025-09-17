
"""
Sistema de Web Scraping para Bulas de Medicamentos - ANVISA
Autor: Sistema automatizado
Data: 2025

Este código demonstra como extrair informações de bulas de medicamentos
do Bulário Eletrônico da ANVISA de forma automatizada.

AVISO LEGAL: Sempre verifique os termos de uso do site antes de fazer scraping.
A ANVISA permite o uso das informações desde que seja citada a fonte.
"""

import requests
import sqlite3
import json
import time
import re
from bs4 import BeautifulSoup
from urllib.parse import urljoin, quote
import pandas as pd
from datetime import datetime
import logging

# Configuração de logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BularioScraper:
    def __init__(self, db_path='medicamentos.db'):
        self.base_url = 'https://consultas.anvisa.gov.br'
        self.bulario_url = 'https://consultas.anvisa.gov.br/#/bulario/'
        self.session = requests.Session()
        self.db_path = db_path

        # Headers para simular um navegador real
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })

        self.init_database()

    def init_database(self):
        """Inicializa o banco de dados com o schema"""
        try:
            conn = sqlite3.connect(self.db_path)
            # Aqui você carregaria o schema que criamos anteriormente
            with open('schema_medicamentos.sql', 'r', encoding='utf-8') as f:
                schema = f.read()
            conn.executescript(schema)
            conn.commit()
            conn.close()
            logger.info("Banco de dados inicializado com sucesso")
        except Exception as e:
            logger.error(f"Erro ao inicializar banco de dados: {e}")

    def buscar_medicamentos(self, termo_busca, pagina=1):
        """
        Busca medicamentos no Bulário da ANVISA
        """
        try:
            # URL da API de busca do Bulário (esta é uma URL hipotética baseada na estrutura comum)
            api_url = f"{self.base_url}/api/bulario/pesquisar"

            params = {
                'filter[nomeProduto]': termo_busca,
                'count': '10',
                'page': pagina
            }

            response = self.session.get(api_url, params=params, timeout=30)

            if response.status_code == 200:
                return response.json()
            else:
                logger.warning(f"Erro na busca: Status {response.status_code}")
                return None

        except requests.RequestException as e:
            logger.error(f"Erro na requisição: {e}")
            return None
        except Exception as e:
            logger.error(f"Erro inesperado: {e}")
            return None

    def extrair_bula_pdf(self, bula_id, tipo='paciente'):
        """
        Extrai informações de uma bula específica
        tipo: 'paciente' ou 'profissional'
        """
        try:
            # URL para download da bula (hipotética)
            pdf_url = f"{self.base_url}/api/bulario/bula/{bula_id}/{tipo}"

            response = self.session.get(pdf_url, timeout=30)

            if response.status_code == 200:
                # Aqui você salvaria o PDF e/ou extrairia o texto
                # Para extrair texto de PDF, você usaria bibliotecas como PyPDF2 ou pdfplumber
                return response.content
            else:
                logger.warning(f"Erro ao baixar bula: Status {response.status_code}")
                return None

        except Exception as e:
            logger.error(f"Erro ao extrair bula: {e}")
            return None

    def extrair_dados_medicamento(self, medicamento_data):
        """
        Extrai e estrutura os dados de um medicamento
        """
        try:
            dados = {
                'nome_comercial': medicamento_data.get('nomeProduto', ''),
                'denominacao_generica': medicamento_data.get('principioAtivo', ''),
                'registro_anvisa': medicamento_data.get('numeroRegistro', ''),
                'categoria_regulatoria': medicamento_data.get('categoria', ''),
                'laboratorio': medicamento_data.get('empresa', ''),
                'data_atualizacao': datetime.now().isoformat()
            }

            return dados

        except Exception as e:
            logger.error(f"Erro ao extrair dados do medicamento: {e}")
            return None

    def salvar_medicamento(self, dados_medicamento):
        """
        Salva os dados do medicamento no banco de dados
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Inserir medicamento
            cursor.execute("""
                INSERT OR REPLACE INTO medicamentos 
                (nome_comercial, denominacao_generica, registro_anvisa, categoria_regulatoria, data_atualizacao)
                VALUES (?, ?, ?, ?, ?)
            """, (
                dados_medicamento['nome_comercial'],
                dados_medicamento['denominacao_generica'],
                dados_medicamento['registro_anvisa'],
                dados_medicamento['categoria_regulatoria'],
                dados_medicamento['data_atualizacao']
            ))

            medicamento_id = cursor.lastrowid
            conn.commit()
            conn.close()

            logger.info(f"Medicamento salvo: {dados_medicamento['nome_comercial']}")
            return medicamento_id

        except Exception as e:
            logger.error(f"Erro ao salvar medicamento: {e}")
            return None

    def processar_bula_texto(self, texto_bula):
        """
        Processa o texto da bula e extrai informações estruturadas
        """
        dados_bula = {
            'indicacoes': [],
            'contraindicacoes': [],
            'reacoes_adversas': [],
            'posologia': '',
            'composicao': '',
            'laboratorio': ''
        }

        try:
            # Expressões regulares para extrair seções específicas
            patterns = {
                'indicacoes': r'(?:INDICAÇ[ÕO]ES?|PARA QUE.*INDICADO)(.*?)(?:CONTRA-INDICAÇ|QUANDO NÃO|$)',
                'contraindicacoes': r'(?:CONTRA-INDICAÇ[ÕO]ES?|QUANDO NÃO DEVO USAR)(.*?)(?:ADVERTÊNCIAS|PRECAUÇÕES|$)',
                'reacoes_adversas': r'(?:REAÇ[ÕO]ES ADVERSAS?|QUAIS OS MALES)(.*?)(?:SUPERDOSE|POSOLOGIA|$)',
                'posologia': r'(?:POSOLOGIA|COMO DEVO USAR)(.*?)(?:REAÇ[ÕO]ES|SUPERDOSE|$)',
                'composicao': r'(?:COMPOSIÇ[ÃA]O|CADA.*CONT[ÉE]M)(.*?)(?:INDICAÇ[ÕO]ES|PARA QUE|$)'
            }

            for secao, pattern in patterns.items():
                match = re.search(pattern, texto_bula, re.IGNORECASE | re.DOTALL)
                if match:
                    conteudo = match.group(1).strip()
                    if secao in ['indicacoes', 'contraindicacoes', 'reacoes_adversas']:
                        # Para listas, dividir por pontos ou quebras de linha
                        itens = [item.strip() for item in re.split(r'[.;\n]', conteudo) if item.strip()]
                        dados_bula[secao] = itens[:10]  # Limitar a 10 itens
                    else:
                        dados_bula[secao] = conteudo[:1000]  # Limitar tamanho do texto

            return dados_bula

        except Exception as e:
            logger.error(f"Erro ao processar texto da bula: {e}")
            return dados_bula

    def executar_coleta_automatica(self, lista_medicamentos):
        """
        Executa a coleta automática para uma lista de medicamentos
        """
        medicamentos_processados = 0

        for medicamento in lista_medicamentos:
            try:
                logger.info(f"Processando: {medicamento}")

                # Buscar medicamento
                resultados = self.buscar_medicamentos(medicamento)

                if resultados and 'content' in resultados:
                    for item in resultados['content'][:5]:  # Processar apenas os 5 primeiros
                        dados = self.extrair_dados_medicamento(item)
                        if dados:
                            medicamento_id = self.salvar_medicamento(dados)
                            if medicamento_id:
                                medicamentos_processados += 1

                # Pausa entre requisições para não sobrecarregar o servidor
                time.sleep(2)

            except Exception as e:
                logger.error(f"Erro ao processar {medicamento}: {e}")
                continue

        logger.info(f"Coleta finalizada. {medicamentos_processados} medicamentos processados.")
        return medicamentos_processados

# Exemplo de uso
def exemplo_uso():
    """
    Exemplo de como usar o scraper
    """
    scraper = BularioScraper()

    # Lista de medicamentos comuns para testar
    medicamentos_teste = [
        'Dipirona',
        'Paracetamol',
        'Ibuprofeno',
        'Amoxicilina',
        'Omeprazol'
    ]

    # Executar coleta
    scraper.executar_coleta_automatica(medicamentos_teste)

    # Consultar dados salvos
    conn = sqlite3.connect(scraper.db_path)
    df = pd.read_sql_query("SELECT * FROM medicamentos LIMIT 10", conn)
    conn.close()

    print("\n=== MEDICAMENTOS COLETADOS ===")
    print(df.to_string())

if __name__ == "__main__":
    exemplo_uso()
