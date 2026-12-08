"""Conexão com o MongoDB hospedado na AWS e utilidades usadas por todo o CRUD."""
import os
from contextlib import contextmanager
from datetime import date, datetime

from dotenv import load_dotenv
from pymongo import MongoClient, ReturnDocument
from pymongo.errors import DuplicateKeyError, WriteError

load_dotenv()


class IntegridadeError(Exception):
    """Violação de restrição (chave, integridade referencial, domínio ou not null)."""


_client = None


def get_db():
    """Retorna o banco 'universidade' (conexão criada na primeira chamada)."""
    global _client
    if _client is None:
        uri = os.getenv("MONGO_URI")
        if not uri:
            raise RuntimeError("Defina MONGO_URI no arquivo .env (veja .env.example)")
        _client = MongoClient(uri, serverSelectionTimeoutMS=8000)
    return _client[os.getenv("MONGO_DB", "universidade")]


@contextmanager
def traduz_erros(colecao):
    """Converte erros do MongoDB (índice único e $jsonSchema) em IntegridadeError."""
    try:
        yield
    except DuplicateKeyError as e:
        chave = (e.details or {}).get("keyValue")
        raise IntegridadeError(
            f"Restrição de unicidade violada em '{colecao}': {chave}"
        ) from e
    except WriteError as e:
        if e.code == 121:  # falha de validação do $jsonSchema
            raise IntegridadeError(
                f"Documento rejeitado pelo $jsonSchema de '{colecao}' "
                "(campo obrigatório ausente, tipo, tamanho ou valor fora do domínio)."
            ) from e
        raise


def existe(colecao, filtro):
    """True se existir ao menos um documento (usado para checar chaves estrangeiras)."""
    return get_db()[colecao].count_documents(filtro, limit=1) > 0


def para_data(valor):
    """Aceita None, date, datetime ou 'AAAA-MM-DD' e devolve datetime (tipo BSON date)."""
    if valor is None or isinstance(valor, datetime):
        return valor
    if isinstance(valor, date):
        return datetime(valor.year, valor.month, valor.day)
    return datetime.strptime(valor, "%Y-%m-%d")


def proximo_id(nome):
    """Substitui o SERIAL do PostgreSQL: incrementa e devolve o contador 'nome'."""
    r = get_db().contadores.find_one_and_update(
        {"_id": nome},
        {"$inc": {"seq": 1}},
        upsert=True,
        return_document=ReturnDocument.AFTER,
    )
    return r["seq"]


def sincronizar_contadores():
    """Ajusta os contadores para o maior id já existente (útil após a migração)."""
    db = get_db()
    maiores = {}

    ultimo_curso = db.cursos.find_one({}, sort=[("_id", -1)])
    maiores["cursos"] = ultimo_curso["_id"] if ultimo_curso else 0

    r = list(db.estudantes.aggregate([
        {"$unwind": "$vinculos"},
        {"$group": {"_id": None, "m": {"$max": "$vinculos.id_vinculo"}}},
    ]))
    maiores["vinculos"] = r[0]["m"] if r else 0

    for nome, maior in maiores.items():
        db.contadores.update_one({"_id": nome}, {"$max": {"seq": maior}}, upsert=True)
