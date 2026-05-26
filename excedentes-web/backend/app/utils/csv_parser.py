import csv
import io
from datetime import datetime
from typing import List, Dict

from ..models import Pedido
from ..database import get_db
from sqlalchemy.ext.asyncio import AsyncSession

def _parse_decimal(value: str) -> float:
    """Converte número brasileiro com vírgula decimal para float.
    Ex.: "1.234,56" -> 1234.56  ;  "123,45" -> 123.45"""
    if value is None:
        return 0.0
    # Remove pontos de milhar e troca vírgula por ponto
    cleaned = value.replace(".", "").replace(",", ".")
    try:
        return float(cleaned)
    except ValueError:
        return 0.0

def _parse_date(value: str) -> datetime.date:
    """Converte data no formato dd/mm/yyyy para datetime.date"""
    try:
        return datetime.strptime(value, "%d/%m/%Y").date()
    except Exception:
        # fallback para ISO ou vazio
        try:
            return datetime.fromisoformat(value).date()
        except Exception:
            return None

def parse_csv(content: bytes) -> List[Dict]:
    """Parseia o CSV de entrada e retorna lista de dicionários prontos para inserção.
    Assume que o arquivo tem cabeçalho com nomes exatos das colunas listadas no requisito.
    """
    stream = io.StringIO(content.decode("utf-8-sig"))
    reader = csv.DictReader(stream, delimiter=";")  # CSV pode ser ; ou ,; tentaremos ; primeiro
    rows = []
    for raw in reader:
        # Normaliza chaves removendo espaços e pontos
        row = {k.strip(): v.strip() for k, v in raw.items()}
        # Converte campos numéricos
        row["Vl. Unitario"] = _parse_decimal(row.get("Vl. Unitario"))
        row["Vl. Solicitado"] = _parse_decimal(row.get("Vl. Solicitado"))
        row["Vl. Atendido"] = _parse_decimal(row.get("Vl. Atendido"))
        row["Vl. Extra"] = _parse_decimal(row.get("Vl. Extra"))
        # Converte datas
        row["Dt. Inclusao"] = _parse_date(row.get("Dt. Inclusao"))
        # Calcula percentual excedente (valor extra / valor solicitado * 100)
        solicitado = row.get("Vl. Solicitado", 0.0) or 0.0
        extra = row.get("Vl. Extra", 0.0) or 0.0
        row["Perc Excedente"] = (extra / solicitado * 100) if solicitado else 0.0
        rows.append(row)
    return rows

async def save_rows(rows: List[Dict], db: AsyncSession):
    """Persiste as linhas do CSV no banco usando os modelos ORM.
    Evita duplicação verificando combinação única de (codigo_pedido, codigo_produto, data_inclusao).
    """
    from ..models import Importacao, Fornecedor, Comprador, Produto, Pedido
    # Primeiro, registrar importação
    importacao = Importacao(
        nome_arquivo="uploaded_file.csv",
        data_importacao=datetime.utcnow().date(),
        linhas_importadas=len(rows),
        status="completed",
        observacao=None,
    )
    db.add(importacao)
    await db.flush()  # obtém ID
    # Dicionários de cache para entidades
    fornecedores_cache = {}
    compradores_cache = {}
    produtos_cache = {}
    for r in rows:
        # Fornecedor
        cod_forn = r.get("Cod. Fornecedor")
        if cod_forn not in fornecedores_cache:
            fornecedor = await db.get(Fornecedor, None, options=None)  # placeholder
            fornecedor = await db.execute(
                Fornecedor.__table__.select().where(Fornecedor.codigo == cod_forn)
            )
            fornecedor = fornecedor.scalar_one_or_none()
            if not fornecedor:
                fornecedor = Fornecedor(codigo=cod_forn, nome=r.get("Ds. Fornec"))
                db.add(fornecedor)
                await db.flush()
            fornecedores_cache[cod_forn] = fornecedor
        # Comprador
        cod_comp = r.get("Cod. Comprador")
        if cod_comp not in compradores_cache:
            comprador = await db.execute(
                Comprador.__table__.select().where(Comprador.codigo == cod_comp)
            )
            comprador = comprador.scalar_one_or_none()
            if not comprador:
                comprador = Comprador(codigo=cod_comp, nome=r.get("Nome Comprador"))
                db.add(comprador)
                await db.flush()
            compradores_cache[cod_comp] = comprador
        # Produto
        cod_prod = r.get("Cod. Produto")
        if cod_prod not in produtos_cache:
            produto = await db.execute(
                Produto.__table__.select().where(Produto.codigo == cod_prod)
            )
            produto = produto.scalar_one_or_none()
            if not produto:
                produto = Produto(codigo=cod_prod, descricao=r.get("Ds. Prod"))
                db.add(produto)
                await db.flush()
            produtos_cache[cod_prod] = produto
        # Pedido
        pedido = Pedido(
            codigo=r.get("Cod. Pedido"),
            data_inclusao=r.get("Dt. Inclusao"),
            fornecedor_id=fornecedores_cache[cod_forn].id,
            comprador_id=compradores_cache[cod_comp].id,
            produto_id=produtos_cache[cod_prod].id,
            valor_unitario=r.get("Vl. Unitario"),
            quantidade_solicitada=int(r.get("Qt. Solicitada", 0) or 0),
            valor_solicitado=r.get("Vl. Solicitado"),
            quantidade_atendida=int(r.get("Qt. Atendida", 0) or 0),
            valor_atendido=r.get("Vl. Atendido"),
            quantidade_extra=int(r.get("Qt. Extra", 0) or 0),
            valor_extra=r.get("Vl. Extra"),
            perc_excedente=r.get("Perc Excedente"),
        )
        # Verifica duplicação por código e data
        exists = await db.execute(
            Pedido.__table__.select().where(
                (Pedido.codigo == pedido.codigo) &
                (Pedido.produto_id == pedido.produto_id) &
                (Pedido.data_inclusao == pedido.data_inclusao)
            )
        )
        if not exists.scalar_one_or_none():
            db.add(pedido)
    await db.commit()
    return importacao.id
