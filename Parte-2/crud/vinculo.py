"""CRUD de vinculo  ->  array 'vinculos' embutido em 'estudantes'.

No modelo relacional o vínculo pode ficar sem estudante (ON DELETE SET NULL);
embutido, ele sempre pertence a um estudante e some junto com ele.
"""
from conexao import IntegridadeError, existe, get_db, para_data, proximo_id, traduz_erros

CAMPOS_EDITAVEIS = {"curso", "data_entrada", "status", "data_saida"}
CAMPOS_DATA = ("data_entrada", "data_saida")


def _checa_curso(curso):
    """FK vinculo.curso -> curso.idCurso"""
    if curso is not None and not existe("cursos", {"_id": int(curso)}):
        raise IntegridadeError(f"Integridade referencial: curso {curso} não existe em 'cursos'")


def _achatar(filtro_estudante, id_vinculo=None, limite=None):
    """Transforma cada item de estudantes.vinculos em um dict com mat_estudante."""
    resultado = []
    for est in get_db().estudantes.find(filtro_estudante, {"vinculos": 1}):
        for v in est.get("vinculos", []):
            if id_vinculo is not None and v.get("id_vinculo") != id_vinculo:
                continue
            resultado.append({"mat_estudante": est["_id"], **v})
            if limite and len(resultado) >= limite:
                return resultado
    return resultado


def criar_vinculo(mat_estudante, curso=None, data_entrada=None, status=None, data_saida=None):
    if not existe("estudantes", {"_id": mat_estudante}):
        raise IntegridadeError(
            f"Integridade referencial: estudante {mat_estudante} não existe em 'estudantes'"
        )
    _checa_curso(curso)
    vinculo = {"id_vinculo": proximo_id("vinculos")}
    opcionais = {
        "curso": int(curso) if curso is not None else None,
        "data_entrada": para_data(data_entrada),
        "status": status,
        "data_saida": para_data(data_saida),
    }
    vinculo.update({k: v for k, v in opcionais.items() if v is not None})
    with traduz_erros("estudantes"):  # valida enum de status e tipos do item
        get_db().estudantes.update_one({"_id": mat_estudante}, {"$push": {"vinculos": vinculo}})
    return {"mat_estudante": mat_estudante, **vinculo}


def ler_vinculo(id_vinculo):
    r = _achatar({"vinculos.id_vinculo": int(id_vinculo)}, int(id_vinculo))
    return r[0] if r else None


def listar_vinculos(mat_estudante=None, limite=50):
    filtro = {"_id": mat_estudante} if mat_estudante else {"vinculos.0": {"$exists": True}}
    return _achatar(filtro, limite=limite)


def atualizar_vinculo(id_vinculo, **campos):
    invalidos = set(campos) - CAMPOS_EDITAVEIS
    if invalidos:
        raise IntegridadeError(
            f"Campos não editáveis: {sorted(invalidos)} (id_vinculo é a chave primária)"
        )
    if not campos:
        raise IntegridadeError("Nenhum campo informado para atualizar")
    _checa_curso(campos.get("curso"))
    if campos.get("curso") is not None:
        campos["curso"] = int(campos["curso"])
    for c in CAMPOS_DATA:
        if c in campos:
            campos[c] = para_data(campos[c])
    sets = {f"vinculos.$.{k}": v for k, v in campos.items()}
    with traduz_erros("estudantes"):
        r = get_db().estudantes.update_one({"vinculos.id_vinculo": int(id_vinculo)}, {"$set": sets})
    if r.matched_count == 0:
        raise IntegridadeError("Vínculo não encontrado")
    return ler_vinculo(id_vinculo)


def deletar_vinculo(id_vinculo):
    """Nenhuma tabela referencia vinculo, então basta remover o item do array."""
    r = get_db().estudantes.update_one(
        {"vinculos.id_vinculo": int(id_vinculo)},
        {"$pull": {"vinculos": {"id_vinculo": int(id_vinculo)}}},
    )
    if r.matched_count == 0:
        raise IntegridadeError("Vínculo não encontrado")
    return {"vinculos_removidos": r.modified_count}
