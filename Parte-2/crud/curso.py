"""CRUD de curso  ->  coleção 'cursos' (_id = idCurso, gerado por contador)."""
from conexao import IntegridadeError, get_db, proximo_id, traduz_erros

CAMPOS_EDITAVEIS = {"nome", "grau", "turno", "campus", "nivel"}


def criar_curso(nome, turno, grau=None, campus=None, nivel=None):
    doc = {"_id": proximo_id("cursos"), "nome": nome, "turno": turno}
    opcionais = {"grau": grau, "campus": campus, "nivel": nivel}
    doc.update({k: v for k, v in opcionais.items() if v is not None})
    with traduz_erros("cursos"):  # enum de turno/grau/nivel e uq_curso
        get_db().cursos.insert_one(doc)
    return doc


def ler_curso(id_curso):
    return get_db().cursos.find_one({"_id": int(id_curso)})


def listar_cursos(filtro=None, limite=20):
    return list(get_db().cursos.find(filtro or {}).limit(limite))


def atualizar_curso(id_curso, **campos):
    invalidos = set(campos) - CAMPOS_EDITAVEIS
    if invalidos:
        raise IntegridadeError(
            f"Campos não editáveis: {sorted(invalidos)} (idCurso é a chave primária)"
        )
    if not campos:
        raise IntegridadeError("Nenhum campo informado para atualizar")
    with traduz_erros("cursos"):
        r = get_db().cursos.update_one({"_id": int(id_curso)}, {"$set": campos})
    if r.matched_count == 0:
        raise IntegridadeError("Curso não encontrado")
    return ler_curso(id_curso)


def deletar_curso(id_curso):
    """ON DELETE SET NULL: vinculo.curso passa a NULL (vinculos embutidos em estudantes)."""
    id_curso = int(id_curso)
    db = get_db()
    if ler_curso(id_curso) is None:
        raise IntegridadeError("Curso não encontrado")
    with traduz_erros("cursos"):
        r = db.estudantes.update_many(
            {"vinculos.curso": id_curso},
            {"$set": {"vinculos.$[v].curso": None}},
            array_filters=[{"v.curso": id_curso}],
        )
        db.cursos.delete_one({"_id": id_curso})
    return {"estudantes_com_vinculo_atualizado": r.modified_count}
