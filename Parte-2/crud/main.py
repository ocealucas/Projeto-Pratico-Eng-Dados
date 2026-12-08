"""Menu interativo do CRUD (MongoDB na AWS).

Para cada operação mostra o efeito no banco: documento ANTES e DEPOIS,
e o resumo dos efeitos em outras coleções nas exclusões.
"""
import json
from datetime import datetime

from pymongo.errors import PyMongoError

from conexao import IntegridadeError, get_db, sincronizar_contadores
from curso import atualizar_curso, criar_curso, deletar_curso, ler_curso, listar_cursos
from estudante import (atualizar_estudante, criar_estudante, deletar_estudante,
                       ler_estudante, listar_estudantes)
from usuario import (atualizar_usuario, criar_usuario, deletar_usuario,
                     ler_usuario, listar_usuarios)
from vinculo import (atualizar_vinculo, criar_vinculo, deletar_vinculo,
                     ler_vinculo, listar_vinculos)


# ---------- entrada e saída ----------
def mostrar(titulo, obj):
    print(f"\n--- {titulo} ---")
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))


def data(s):
    return datetime.strptime(s, "%Y-%m-%d")


def lista(s):
    return [x.strip() for x in s.split(",") if x.strip()]


def pedir(rotulo, conv=str, obrigatorio=False):
    """Lê um valor. Vazio = não informado (None), a menos que seja obrigatório."""
    while True:
        v = input(f"{rotulo}{'*' if obrigatorio else ''}: ").strip()
        if not v:
            if obrigatorio:
                print("  campo obrigatório")
                continue
            return None
        try:
            return conv(v)
        except ValueError:
            print("  valor inválido")


def coletar_campos(spec):
    """Vazio = manter o valor atual; '-' = gravar NULL; senão converte e atualiza."""
    campos = {}
    print("(Enter = manter | - = apagar o valor)")
    for campo, rotulo, conv in spec:
        while True:
            v = input(f"{rotulo}: ").strip()
            if not v:
                break
            if v == "-":
                campos[campo] = None
                break
            try:
                campos[campo] = conv(v)
                break
            except ValueError:
                print("  valor inválido")
    return campos


# ---------- fluxo genérico do submenu ----------
def submenu(nome, pk_rotulo, pk_conv, criar, ler, listar, atualizar, deletar, spec_edicao):
    while True:
        print(f"\n===== {nome.upper()} =====")
        print("1) Criar   2) Ler um   3) Listar   4) Atualizar   5) Deletar   0) Voltar")
        op = input("> ").strip()
        if op == "0":
            return
        try:
            if op == "1":
                mostrar("DOCUMENTO INSERIDO", criar())
            elif op == "2":
                pk = pedir(pk_rotulo, pk_conv, True)
                doc = ler(pk)
                mostrar("RESULTADO", doc) if doc else print("Não encontrado.")
            elif op == "3":
                docs = listar()
                mostrar(f"{len(docs)} REGISTRO(S) (limite de exibição aplicado)", docs)
            elif op == "4":
                pk = pedir(pk_rotulo, pk_conv, True)
                antes = ler(pk)
                if not antes:
                    print("Não encontrado.")
                    continue
                mostrar("ANTES", antes)
                campos = coletar_campos(spec_edicao)
                mostrar("DEPOIS", atualizar(pk, **campos))
            elif op == "5":
                pk = pedir(pk_rotulo, pk_conv, True)
                antes = ler(pk)
                if not antes:
                    print("Não encontrado.")
                    continue
                mostrar("SERÁ REMOVIDO", antes)
                if input("Confirma? (s/N) ").strip().lower() != "s":
                    continue
                mostrar("EFEITOS NAS OUTRAS COLEÇÕES", deletar(pk))
                print("Ainda existe no banco?", "SIM" if ler(pk) else "NÃO")
            else:
                print("Opção inválida.")
        except IntegridadeError as e:
            print(f"\n[ERRO DE INTEGRIDADE] {e}")
        except PyMongoError as e:
            print(f"\n[ERRO NO BANCO] {e}")


# ---------- entradas específicas de cada entidade ----------
def novo_usuario():
    cpf = pedir("CPF (até 13 dígitos)", int, True)
    nome = pedir("Nome", str, True)
    return criar_usuario(
        cpf, nome,
        data_nascimento=pedir("Data de nascimento (AAAA-MM-DD)", data),
        email=pedir("E-mails (separados por vírgula)", lista),
        telefone=pedir("Telefones (separados por vírgula)", lista),
        login=pedir("Login"),
        senha=pedir("Senha"),
    )


def novo_curso():
    nome = pedir("Nome", str, True)
    turno = pedir("Turno (Matutino/Vespertino/Noturno/Turno Indefinido)", str, True)
    return criar_curso(
        nome, turno,
        grau=pedir("Grau (Bacharelado/Licenciatura Plena)"),
        campus=pedir("Campus"),
        nivel=pedir("Nível (Graduação/Mestrado/Doutorado/Lato)"),
    )


def novo_estudante():
    mat = pedir("Matrícula (até 7 caracteres)", str, True)
    return criar_estudante(
        mat,
        cpf=pedir("CPF do usuário (deve existir)", int),
        MC=pedir("MC", float),
        ano_ingresso=pedir("Ano de ingresso", int),
    )


def novo_vinculo():
    mat = pedir("Matrícula do estudante (deve existir)", str, True)
    return criar_vinculo(
        mat,
        curso=pedir("ID do curso (deve existir)", int),
        data_entrada=pedir("Data de entrada (AAAA-MM-DD)", data),
        status=pedir("Status (Ativo/Cancelada/Formando/Graduado)"),
        data_saida=pedir("Data de saída (AAAA-MM-DD)", data),
    )


def listar_vinculos_menu():
    return listar_vinculos(pedir("Filtrar por matrícula (Enter = todos)"))


def main():
    try:
        get_db().command("ping")
    except Exception as e:  # noqa: BLE001
        print(f"Não foi possível conectar ao MongoDB: {e}")
        print("Confira o .env, a porta 27017 no Security Group da EC2 e se o mongod está ativo.")
        return
    sincronizar_contadores()
    print("Conectado ao MongoDB na AWS.")

    entidades = {
        "1": ("Usuário", dict(pk_rotulo="CPF", pk_conv=int, criar=novo_usuario, ler=ler_usuario,
                              listar=listar_usuarios, atualizar=atualizar_usuario,
                              deletar=deletar_usuario,
                              spec_edicao=[("nome", "Nome", str),
                                           ("data_nascimento", "Data de nascimento (AAAA-MM-DD)", data),
                                           ("email", "E-mails (vírgula)", lista),
                                           ("telefone", "Telefones (vírgula)", lista),
                                           ("login", "Login", str), ("senha", "Senha", str)])),
        "2": ("Estudante", dict(pk_rotulo="Matrícula", pk_conv=str, criar=novo_estudante,
                                ler=ler_estudante, listar=listar_estudantes,
                                atualizar=atualizar_estudante, deletar=deletar_estudante,
                                spec_edicao=[("cpf", "CPF do usuário", int), ("MC", "MC", float),
                                             ("ano_ingresso", "Ano de ingresso", int)])),
        "3": ("Vínculo", dict(pk_rotulo="ID do vínculo", pk_conv=int, criar=novo_vinculo,
                              ler=ler_vinculo, listar=listar_vinculos_menu,
                              atualizar=atualizar_vinculo, deletar=deletar_vinculo,
                              spec_edicao=[("curso", "ID do curso", int),
                                           ("data_entrada", "Data de entrada (AAAA-MM-DD)", data),
                                           ("status", "Status", str),
                                           ("data_saida", "Data de saída (AAAA-MM-DD)", data)])),
        "4": ("Curso", dict(pk_rotulo="ID do curso", pk_conv=int, criar=novo_curso,
                            ler=ler_curso, listar=listar_cursos, atualizar=atualizar_curso,
                            deletar=deletar_curso,
                            spec_edicao=[("nome", "Nome", str), ("grau", "Grau", str),
                                         ("turno", "Turno", str), ("campus", "Campus", str),
                                         ("nivel", "Nível", str)])),
    }
    while True:
        print("\n===== MENU PRINCIPAL =====\n1) Usuário  2) Estudante  3) Vínculo  4) Curso  0) Sair")
        op = input("> ").strip()
        if op == "0":
            break
        if op in entidades:
            nome, cfg = entidades[op]
            submenu(nome, **cfg)
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    main()
