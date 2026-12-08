"""CRUD de usuario  ->  coleção 'usuarios' (_id = cpf)."""
from conexao import IntegridadeError, get_db, para_data, traduz_erros

CAMPOS_EDITAVEIS = {"nome", "data_nascimento", "email", "telefone", "login", "senha"}


def criar_usuario(cpf, nome, data_nascimento=None, email=None, telefone=None,
                  login=None, senha=None):
    cpf = int(cpf)
    if not 0 <= cpf < 10**13:  # NUMERIC(13)
        raise IntegridadeError("CPF deve ter no máximo 13 dígitos")
    doc = {"_id": cpf, "nome": nome}
    opcionais = {
        "data_nascimento": para_data(data_nascimento),
        "email": email,
        "telefone": telefone,
        "login": login,
        "senha": senha,
    }
    doc.update({k: v for k, v in opcionais.items() if v is not None})
    with traduz_erros("usuarios"):  # PK (_id), UNIQUE(login), NOT NULL e domínios
        get_db().usuarios.insert_one(doc)
    return doc


def ler_usuario(cpf):
    return get_db().usuarios.find_one({"_id": int(cpf)})


def listar_usuarios(filtro=None, limite=20):
    return list(get_db().usuarios.find(filtro or {}).limit(limite))


def atualizar_usuario(cpf, **campos):
    invalidos = set(campos) - CAMPOS_EDITAVEIS
    if invalidos:
        raise IntegridadeError(
            f"Campos não editáveis: {sorted(invalidos)} (o cpf é a chave primária)"
        )
    if not campos:
        raise IntegridadeError("Nenhum campo informado para atualizar")
    if "data_nascimento" in campos:
        campos["data_nascimento"] = para_data(campos["data_nascimento"])
    with traduz_erros("usuarios"):
        r = get_db().usuarios.update_one({"_id": int(cpf)}, {"$set": campos})
    if r.matched_count == 0:
        raise IntegridadeError("Usuário não encontrado")
    return ler_usuario(cpf)


def deletar_usuario(cpf):
    """ON DELETE SET NULL: professor.cpf e estudante.cpf passam a NULL."""
    cpf = int(cpf)
    db = get_db()
    if ler_usuario(cpf) is None:
        raise IntegridadeError("Usuário não encontrado")
    with traduz_erros("usuarios"):
        prof = db.professores.update_many({"cpf": cpf}, {"$set": {"cpf": None}})
        est = db.estudantes.update_many({"cpf": cpf}, {"$set": {"cpf": None}})
        db.usuarios.delete_one({"_id": cpf})
    return {
        "professores_com_cpf_nulo": prof.modified_count,
        "estudantes_com_cpf_nulo": est.modified_count,
    }
