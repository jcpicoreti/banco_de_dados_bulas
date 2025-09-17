# Guia de Instalação e Uso - Sistema de Scraping de Medicamentos

## 📋 Pré-requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)
- Conexão com a internet
- 1GB de espaço livre em disco (para banco de dados e PDFs)

## 🚀 Instalação

### 1. Clone ou baixe os arquivos do projeto
```bash
# Se usando Git
git clone <seu-repositorio>
cd medicamentos-scraper

# Ou crie uma pasta e coloque todos os arquivos Python
mkdir medicamentos-scraper
cd medicamentos-scraper
```

### 2. Crie um ambiente virtual (recomendado)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Instale as dependências
```bash
pip install -r requirements.txt
```

### 4. Instale drivers para Selenium (se necessário)
```bash
# Para Chrome
# Baixe o ChromeDriver de https://chromedriver.chromium.org/
# Adicione ao PATH ou coloque na pasta do projeto

# Para Firefox
# Baixe o GeckoDriver de https://github.com/mozilla/geckodriver/releases
```

## 🎯 Como Usar

### 1. Configuração Inicial

```python
from bulario_scraper import BularioScraper

# Criar instância do scraper
scraper = BularioScraper(db_path='meu_banco.db')
```

### 2. Buscar um medicamento específico

```python
# Buscar por nome
resultados = scraper.buscar_medicamentos('Dipirona')
print(resultados)
```

### 3. Executar coleta automática

```python
# Lista de medicamentos para coletar
medicamentos = ['Paracetamol', 'Ibuprofeno', 'Omeprazol']

# Executar coleta
scraper.executar_coleta_automatica(medicamentos)
```

### 4. Consultar dados coletados

```python
import sqlite3
import pandas as pd

# Conectar ao banco
conn = sqlite3.connect('meu_banco.db')

# Consultar medicamentos
df = pd.read_sql_query("SELECT * FROM medicamentos LIMIT 10", conn)
print(df)

# Consultar indicações
indicacoes = pd.read_sql_query("""
    SELECT m.nome_comercial, i.indicacao 
    FROM medicamentos m 
    JOIN indicacoes i ON m.id = i.medicamento_id
    LIMIT 10
""", conn)

conn.close()
```

## 📊 Estrutura dos Dados

### Principais Tabelas:

1. **medicamentos**: Informações básicas
   - id, nome_comercial, denominacao_generica, registro_anvisa

2. **indicacoes**: Para que serve
   - medicamento_id, indicacao, cid_10

3. **contraindicacoes**: Quando não usar
   - medicamento_id, contraindicacao, gravidade

4. **reacoes_adversas**: Efeitos colaterais
   - medicamento_id, reacao, frequencia, gravidade

5. **posologias**: Como usar
   - medicamento_id, populacao, dose_inicial, frequencia

## ⚙️ Configurações Avançadas

### Modificar configurações no config.py:

```python
# Alterar delay entre requisições (não sobrecarregar servidor)
SCRAPING_CONFIG['delay_between_requests'] = 3  # 3 segundos

# Alterar número de medicamentos por lote
SCRAPING_CONFIG['batch_size'] = 5

# Adicionar medicamentos prioritários
MEDICAMENTOS_PRIORITARIOS.extend(['Novo Medicamento 1', 'Novo Medicamento 2'])
```

### Automatizar coleta diária:

```python
import schedule
import time

def coleta_diaria():
    scraper = BularioScraper()
    scraper.executar_coleta_automatica(['Dipirona', 'Paracetamol'])

# Agendar para todo dia às 02:00
schedule.every().day.at("02:00").do(coleta_diaria)

while True:
    schedule.run_pending()
    time.sleep(60)  # Verificar a cada minuto
```

## 🔍 Fontes de Dados Recomendadas

### 1. **Bulário Eletrônico da ANVISA** (Principal)
- URL: https://consultas.anvisa.gov.br/#/bulario/
- Contém: Bulas oficiais de todos os medicamentos registrados
- Formato: PDFs e dados estruturados

### 2. **Dados Abertos - Medicamentos Registrados**
- URL: https://dados.gov.br/dados/conjuntos-dados/medicamentos-registrados-no-brasil
- Contém: Lista oficial de medicamentos registrados
- Formato: CSV/JSON

### 3. **ProDoctor Medicamentos**
- URL: https://prodoctor.net/medicamentos/
- Contém: Base de dados revisada por equipe técnica
- Formato: Interface web (necessário API ou scraping)

### 4. **Consulta Remédios**
- URL: https://consultaremedios.com.br/bulas
- Contém: Bulas e preços de medicamentos
- Formato: Interface web

### 5. **Banco de Preços em Saúde (BPS)**
- URL: http://bps.saude.gov.br/
- Contém: Preços de medicamentos em compras públicas
- Formato: Interface web

## ⚠️ Considerações Legais e Éticas

1. **Respeite os Termos de Uso** dos sites
2. **Implemente delays** entre requisições (2-5 segundos)
3. **Cite a fonte** ao usar os dados (especialmente ANVISA)
4. **Não sobrecarregue** os servidores
5. **Mantenha os dados atualizados** (bulas podem mudar)

## 🐛 Solução de Problemas

### Erro de conexão:
```python
# Verificar conectividade
import requests
response = requests.get('https://consultas.anvisa.gov.br/')
print(response.status_code)  # Deve ser 200
```

### Banco de dados não criado:
```python
# Verificar se o arquivo schema existe
import os
print(os.path.exists('schema_medicamentos.sql'))

# Recriar banco manualmente
scraper = BularioScraper()
scraper.init_database()
```

### Selenium não funciona:
```bash
# Instalar Chrome e ChromeDriver
# Windows: Baixar do site oficial
# Ubuntu: sudo apt-get install chromium-chromedriver
# Mac: brew install chromedriver
```

## 📈 Expandindo o Sistema

### Adicionar nova fonte de dados:
1. Criar nova classe herdando de `BularioScraper`
2. Implementar métodos específicos da fonte
3. Adicionar mapeamento de campos
4. Testar com dados pequenos

### Criar API REST:
```python
from flask import Flask, jsonify
import sqlite3

app = Flask(__name__)

@app.route('/medicamentos/<nome>')
def buscar_medicamento(nome):
    conn = sqlite3.connect('medicamentos.db')
    # Sua consulta aqui
    return jsonify(resultado)

if __name__ == '__main__':
    app.run(debug=True)
```

### Integração com aplicativos:
- Use a API REST para conectar com apps móveis
- Exporte dados em JSON para integração
- Crie webhooks para atualizações automáticas

## 📞 Suporte

Para dúvidas ou problemas:
1. Verifique o arquivo de log: `logs/scraper.log`
2. Consulte a documentação das bibliotecas usadas
3. Verifique se as URLs das fontes não mudaram
4. Teste com medicamentos simples primeiro

## 🔄 Atualizações

O sistema deve ser atualizado regularmente porque:
- Sites podem mudar de estrutura
- Novas bulas são publicadas
- Regulamentações podem mudar
- Medicamentos podem ser descontinuados

Programe verificações automáticas mensais.
