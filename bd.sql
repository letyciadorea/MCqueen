-- Tabela: vagas
CREATE TABLE vagas (
    id INTEGER PRIMARY KEY,
    numero TEXT,
    tipo TEXT,
    status TEXT,
    placa TEXT
);

-- Tabela: clientes
CREATE TABLE clientes (
    id INTEGER PRIMARY KEY,
    nome TEXT,
    telefone TEXT,
    email TEXT,
    documento TEXT
);

-- Tabela: veiculos
CREATE TABLE veiculos (
    id INTEGER PRIMARY KEY,
    placa TEXT,
    modelo TEXT,
    cor TEXT,
    tamanho TEXT,
    tipo TEXT,
    ano INTEGER,
    clienteId INTEGER
);