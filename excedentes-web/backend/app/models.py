from sqlalchemy import Column, Integer, String, Date, Numeric, ForeignKey, Text
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class Importacao(Base):
    __tablename__ = "importacoes"
    id = Column(Integer, primary_key=True, index=True)
    nome_arquivo = Column(String(255), nullable=False)
    data_importacao = Column(Date, nullable=False)
    linhas_importadas = Column(Integer, nullable=False)
    status = Column(String(20), nullable=False)
    observacao = Column(Text)

class Fornecedor(Base):
    __tablename__ = "fornecedores"
    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(50), unique=True, nullable=False)
    nome = Column(String(255), nullable=False)
    pedidos = relationship("Pedido", back_populates="fornecedor")

class Comprador(Base):
    __tablename__ = "compradores"
    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(50), unique=True, nullable=False)
    nome = Column(String(255), nullable=False)
    pedidos = relationship("Pedido", back_populates="comprador")

class Produto(Base):
    __tablename__ = "produtos"
    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(50), unique=True, nullable=False)
    descricao = Column(String(255), nullable=False)
    pedidos = relationship("Pedido", back_populates="produto")

class Pedido(Base):
    __tablename__ = "pedidos"
    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(50), nullable=False)
    data_inclusao = Column(Date, nullable=False)
    fornecedor_id = Column(Integer, ForeignKey("fornecedores.id"))
    comprador_id = Column(Integer, ForeignKey("compradores.id"))
    produto_id = Column(Integer, ForeignKey("produtos.id"))
    valor_unitario = Column(Numeric(15, 2))
    quantidade_solicitada = Column(Integer)
    valor_solicitado = Column(Numeric(15, 2))
    quantidade_atendida = Column(Integer)
    valor_atendido = Column(Numeric(15, 2))
    quantidade_extra = Column(Integer)
    valor_extra = Column(Numeric(15, 2))
    perc_excedente = Column(Numeric(5, 2))

    fornecedor = relationship("Fornecedor", back_populates="pedidos")
    comprador = relationship("Comprador", back_populates="pedidos")
    produto = relationship("Produto", back_populates="pedidos")
