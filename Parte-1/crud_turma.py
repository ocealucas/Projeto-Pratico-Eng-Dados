import psycopg2
from getpass import getpass

con = psycopg2.connect(
    host="atividade2-engdados.cs0qspyuddja.us-east-1.rds.amazonaws.com",
    port=5432, dbname="postgres", user="postgres",
    password=getpass("Senha do banco: "),
    options="-c search_path=universidade",
)

COLUNAS = "id_turma, cod_disc, numero, ano, semestre"

def mostrar(titulo, id_turma=None):
    print(f"\n--- {titulo} ---")
    with con, con.cursor() as cur:
        if id_turma is None:
            cur.execute(f"SELECT {COLUNAS} FROM turma ORDER BY id_turma")
        else:
            cur.execute(f"SELECT {COLUNAS} FROM turma WHERE id_turma = %s", (id_turma,))
        linhas = cur.fetchall()
    if not linhas:
        print("(nenhum registro)")
    for l in linhas:
        print(l)

def criar():
    with con, con.cursor() as cur:
        cur.execute("SELECT COALESCE(MAX(id_turma), 0) + 1 FROM turma")
        sugerido = cur.fetchone()[0]
    id_turma = input(f"ID da turma (vazio = {sugerido}): ").strip() or str(sugerido)
    cod_disc = input("Codigo da disciplina (ex: COMP0212): ").strip()
    numero = input("Numero da turma: ").strip() or None
    ano = input("Ano (ex: 2017): ").strip() or None
    semestre = input("Semestre (1 ou 2): ").strip() or None
    mostrar("ANTES", int(id_turma))
    try:
        with con, con.cursor() as cur:
            cur.execute(
                "INSERT INTO turma (id_turma, cod_disc, numero, ano, semestre) "
                "VALUES (%s, %s, %s, %s, %s)",
                (id_turma, cod_disc, numero, ano, semestre))
        print("Inserido com sucesso.")
    except psycopg2.Error as e:
        print("Erro:", e.pgerror or e)
    mostrar("DEPOIS", int(id_turma))

def ler():
    id_turma = input("ID da turma (vazio = listar todas): ").strip()
    mostrar("LEITURA", int(id_turma) if id_turma else None)

def atualizar():
    id_turma = int(input("ID da turma a alterar: ").strip())
    mostrar("ANTES", id_turma)
    numero = input("Novo numero da turma: ").strip() or None
    try:
        with con, con.cursor() as cur:
            cur.execute("UPDATE turma SET numero = %s WHERE id_turma = %s",
                        (numero, id_turma))
            print(f"{cur.rowcount} linha(s) alterada(s).")
    except psycopg2.Error as e:
        print("Erro:", e.pgerror or e)
    mostrar("DEPOIS", id_turma)

def remover():
    id_turma = int(input("ID da turma a remover: ").strip())
    mostrar("ANTES", id_turma)
    try:
        with con, con.cursor() as cur:
            cur.execute("DELETE FROM turma WHERE id_turma = %s", (id_turma,))
            print(f"{cur.rowcount} linha(s) removida(s).")
    except psycopg2.Error as e:
        print("Erro:", e.pgerror or e)
    mostrar("DEPOIS", id_turma)

def menu():
    opcoes = {"1": criar, "2": ler, "3": atualizar, "4": remover}
    while True:
        print("\n=== CRUD TURMA ===")
        print("1 - Inserir   2 - Ler   3 - Atualizar   4 - Remover   0 - Sair")
        op = input("Escolha: ").strip()
        if op == "0":
            break
        try:
            opcoes.get(op, lambda: print("Opcao invalida."))()
        except ValueError:
            print("Valor invalido (o ID precisa ser um numero).")
    con.close()

menu()