CREATE TABLE importacoes (
    id SERIAL PRIMARY KEY,
    nome_arquivo VARCHAR(255) NOT NULL,
    data_importacao TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    linhas_importadas INT NOT NULL,
    status VARCHAR(20) NOT NULL,
    observacao TEXT
);

CREATE TABLE fornecedores (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(50) UNIQUE NOT NULL,
    nome VARCHAR(255) NOT NULL
);

CREATE TABLE compradores (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(50) UNIQUE NOT NULL,
    nome VARCHAR(255) NOT NULL
);

CREATE TABLE produtos (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(50) UNIQUE NOT NULL,
    descricao VARCHAR(255) NOT NULL
);

CREATE TABLE pedidos (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(50) NOT NULL,
    data_inclusao DATE NOT NULL,
    fornecedor_id INT REFERENCES fornecedores(id),
    comprador_id INT REFERENCES compradores(id),
    produto_id INT REFERENCES produtos(id),
    valor_unitario NUMERIC(15,2),
    quantidade_solicitada INT,
    valor_solicitado NUMERIC(15,2),
    quantidade_atendida INT,
    valor_atendido NUMERIC(15,2),
    quantidade_extra INT,
    valor_extra NUMERIC(15,2),
    perc_excedente NUMERIC(5,2)
);

CREATE INDEX idx_pedidos_data ON pedidos(data_inclusao);
