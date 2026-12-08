"""CRUD de estudante  ->  coleção 'estudantes' (_id = mat_estudante).

Os vínculos e planos ficam embutidos no documento (veja vinculo.py).
"""
from conexao import IntegridadeError, existe, get_db, traduz_erros

CAMPOS_EDITAVEIS = {"cpf", "MC", "ano_ingresso"}


def _checa_cpf(cpf):
    """FK estudante.cpf -> usuario.cpf"""
    if cpf is not None and not existe("usuarios", {"_id": int(cpf)}):
        raise IntegridadeError(f"Integridade referencial: cpf {cpf} não existe em 'usuarios'")


def criar_estudante(mat_estudante, cpf=None, MC=None, ano_ingresso=None):
    _checa_cpf(cpf)
    doc = {"_id": mat_estudante, "vinculos": [], "planos": []}
    if cpf is not None:
        doc["cpf"] = int(cpf)
    if MC is not None:
        doc["MC"] = MC
    if ano_ingresso is not None:
        doc["ano_ingresso"] = int(ano_ingresso)
    with traduz_erros("estudantes"):  # PK, uq_cpf, domínio matricula
        get_db().estudantes.insert_one(doc)
    return doc


def ler_estudante(mat_estudante):
    return get_db().estudantes.find_one({"_id": mat_estudante})


def listar_estudantes(filtro=None, limite=20):
    return list(get_db().estudantes.find(filtro or {}).limit(limite))


def atualizar_estudante(mat_estudante, **campos):
    invalidos = set(campos) - CAMPOS_EDITAVEIS
    if invalidos:
        raise IntegridadeError(
            f"Campos não editáveis: {sorted(invalidos)} "
            "(a matrícula é a chave primária; vínculos têm CRUD próprio)"
        )
    if not campos:
        raise IntegridadeError("Nenhum campo informado para atualizar")
    _checa_cpf(campos.get("cpf"))
    if campos.get("cpf") is not None:
        campos["cpf"] = int(campos["cpf"])
    with traduz_erros("estudantes"):
        r = get_db().estudantes.update_one({"_id": mat_estudante}, {"$set": campos})
    if r.matched_count == 0:
        raise IntegridadeError("Estudante não encontrado")
    return ler_estudante(mat_estudante)


def deletar_estudante(mat_estudante):
    """cursa: ON DELETE CASCADE (apaga as matrículas em turmas).
    vinculo e plano estão embutidos, então saem junto com o documento."""
    db = get_db()
    est = ler_estudante(mat_estudante)
    if est is None:
        raise IntegridadeError("Estudante não encontrado")
    with traduz_erros("estudantes"):
        m = db.matriculas.delete_many({"mat_estudante": mat_estudante})
        db.estudantes.delete_one({"_id": mat_estudante})
    return {
        "matriculas_removidas": m.deleted_count,
        "vinculos_embutidos_removidos": len(est.get("vinculos", [])),
        "planos_embutidos_removidos": len(est.get("planos", [])),
    }
