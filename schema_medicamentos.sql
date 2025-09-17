

-- Tabela principal de medicamentos
CREATE TABLE IF NOT EXISTS medicamentos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_comercial VARCHAR(255) NOT NULL,
    denominacao_generica VARCHAR(255) NOT NULL,
    registro_anvisa VARCHAR(50) UNIQUE NOT NULL,
    categoria_regulatoria VARCHAR(50), -- Genérico, Similar, Referência, Fitoterápico, etc.
    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de princípios ativos
CREATE TABLE IF NOT EXISTS principios_ativos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome VARCHAR(255) NOT NULL UNIQUE,
    dcb VARCHAR(255), -- Denominação Comum Brasileira
    cas_number VARCHAR(50), -- Chemical Abstracts Service Number
    classe_terapeutica VARCHAR(255)
);

-- Relacionamento medicamento-princípio ativo (muitos para muitos)
CREATE TABLE IF NOT EXISTS medicamento_principio_ativo (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicamento_id INTEGER,
    principio_ativo_id INTEGER,
    concentracao VARCHAR(100),
    unidade_medida VARCHAR(20),
    FOREIGN KEY (medicamento_id) REFERENCES medicamentos(id),
    FOREIGN KEY (principio_ativo_id) REFERENCES principios_ativos(id)
);

-- Tabela de laboratórios/fabricantes
CREATE TABLE IF NOT EXISTS laboratorios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome VARCHAR(255) NOT NULL,
    razao_social VARCHAR(255),
    cnpj VARCHAR(18) UNIQUE,
    endereco TEXT,
    telefone VARCHAR(20),
    email VARCHAR(100),
    site VARCHAR(255),
    pais VARCHAR(100)
);

-- Tabela de apresentações comerciais
CREATE TABLE IF NOT EXISTS apresentacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicamento_id INTEGER,
    forma_farmaceutica VARCHAR(100), -- comprimido, cápsula, solução, etc.
    via_administracao VARCHAR(100), -- oral, intravenosa, tópica, etc.
    quantidade VARCHAR(50), -- número de unidades na embalagem
    embalagem VARCHAR(100),
    preco_pmc DECIMAL(10,2), -- Preço Máximo ao Consumidor
    preco_pmvg DECIMAL(10,2), -- Preço Máximo de Venda ao Governo
    data_preco DATE,
    FOREIGN KEY (medicamento_id) REFERENCES medicamentos(id)
);

-- Tabela de indicações terapêuticas
CREATE TABLE IF NOT EXISTS indicacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicamento_id INTEGER,
    indicacao TEXT NOT NULL,
    cid_10 VARCHAR(10), -- Código CID-10 da doença
    FOREIGN KEY (medicamento_id) REFERENCES medicamentos(id)
);

-- Tabela de contraindicações
CREATE TABLE IF NOT EXISTS contraindicacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicamento_id INTEGER,
    contraindicacao TEXT NOT NULL,
    gravidade VARCHAR(20), -- Absoluta, Relativa
    FOREIGN KEY (medicamento_id) REFERENCES medicamentos(id)
);

-- Tabela de efeitos adversos/reações adversas
CREATE TABLE IF NOT EXISTS reacoes_adversas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicamento_id INTEGER,
    reacao TEXT NOT NULL,
    frequencia VARCHAR(50), -- Muito comum, Comum, Incomum, Rara, Muito rara
    gravidade VARCHAR(20), -- Leve, Moderada, Grave
    sistema_orgao VARCHAR(100), -- Sistema cardiovascular, nervoso, etc.
    FOREIGN KEY (medicamento_id) REFERENCES medicamentos(id)
);

-- Tabela de interações medicamentosas
CREATE TABLE IF NOT EXISTS interacoes_medicamentosas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicamento_id INTEGER,
    medicamento_interacao_id INTEGER,
    tipo_interacao VARCHAR(100), -- Farmacocinética, Farmacodinâmica
    mecanismo TEXT,
    significancia_clinica VARCHAR(50), -- Alta, Moderada, Baixa
    conduta TEXT,
    FOREIGN KEY (medicamento_id) REFERENCES medicamentos(id),
    FOREIGN KEY (medicamento_interacao_id) REFERENCES medicamentos(id)
);

-- Tabela de posologia
CREATE TABLE IF NOT EXISTS posologias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicamento_id INTEGER,
    populacao VARCHAR(100), -- Adultos, Crianças, Idosos, etc.
    indicacao VARCHAR(255),
    dose_inicial VARCHAR(100),
    dose_manutencao VARCHAR(100),
    dose_maxima VARCHAR(100),
    frequencia VARCHAR(100),
    duracao_tratamento VARCHAR(100),
    observacoes TEXT,
    FOREIGN KEY (medicamento_id) REFERENCES medicamentos(id)
);

-- Tabela de características farmacológicas
CREATE TABLE IF NOT EXISTS caracteristicas_farmacologicas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicamento_id INTEGER,
    mecanismo_acao TEXT,
    farmacocinetica TEXT,
    farmacodinamica TEXT,
    tempo_inicio_acao VARCHAR(100),
    duracao_acao VARCHAR(100),
    meia_vida VARCHAR(100),
    metabolismo TEXT,
    excrecao TEXT,
    FOREIGN KEY (medicamento_id) REFERENCES medicamentos(id)
);

-- Tabela de precauções e advertências
CREATE TABLE IF NOT EXISTS precaucoes_advertencias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicamento_id INTEGER,
    tipo VARCHAR(50), -- Precaução, Advertência
    populacao_especial VARCHAR(100), -- Gestantes, Lactantes, Crianças, etc.
    descricao TEXT NOT NULL,
    categoria_risco VARCHAR(10), -- A, B, C, D, X para gravidez
    FOREIGN KEY (medicamento_id) REFERENCES medicamentos(id)
);

-- Tabela de armazenamento e conservação
CREATE TABLE IF NOT EXISTS armazenamento (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicamento_id INTEGER,
    temperatura_conservacao VARCHAR(100),
    condicoes_especiais TEXT,
    prazo_validade_fechado INTEGER, -- em meses
    prazo_validade_aberto INTEGER, -- em dias após abertura
    caracteristicas_fisicas TEXT,
    FOREIGN KEY (medicamento_id) REFERENCES medicamentos(id)
);

-- Tabela de excipientes
CREATE TABLE IF NOT EXISTS excipientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome VARCHAR(255) NOT NULL UNIQUE,
    funcao VARCHAR(100), -- conservante, corante, edulcorante, etc.
    alertas TEXT -- alertas para alérgicos, diabéticos, etc.
);

-- Relacionamento medicamento-excipiente
CREATE TABLE IF NOT EXISTS medicamento_excipiente (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicamento_id INTEGER,
    excipiente_id INTEGER,
    quantidade VARCHAR(100),
    FOREIGN KEY (medicamento_id) REFERENCES medicamentos(id),
    FOREIGN KEY (excipiente_id) REFERENCES excipientes(id)
);

-- Tabela para rastreamento de alterações de bula
CREATE TABLE IF NOT EXISTS historico_bulas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicamento_id INTEGER,
    data_alteracao DATE,
    tipo_alteracao VARCHAR(100), -- Inclusão, Exclusão, Alteração
    secao_alterada VARCHAR(100), -- Indicações, Contraindicações, etc.
    descricao_alteracao TEXT,
    fonte VARCHAR(255), -- URL da bula ou fonte
    FOREIGN KEY (medicamento_id) REFERENCES medicamentos(id)
);

-- Tabela para dados de superdose
CREATE TABLE IF NOT EXISTS superdose (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicamento_id INTEGER,
    sintomas TEXT,
    tratamento TEXT,
    antidoto VARCHAR(255),
    medidas_gerais TEXT,
    FOREIGN KEY (medicamento_id) REFERENCES medicamentos(id)
);

-- Tabela de classificação controlada
CREATE TABLE IF NOT EXISTS classificacao_controlada (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicamento_id INTEGER,
    tipo_controle VARCHAR(50), -- A1, A2, A3, B1, B2, C1, C2, etc.
    receituario_especial BOOLEAN,
    retencao_receita BOOLEAN,
    lista_controle VARCHAR(100), -- Lista da Portaria 344/98
    FOREIGN KEY (medicamento_id) REFERENCES medicamentos(id)
);

