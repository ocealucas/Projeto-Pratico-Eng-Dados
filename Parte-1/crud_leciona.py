import psycopg2
from getpass import getpass

con = psycopg2.connect(
    host="atividade2-engdados.cs0qspyuddja.us-east-1.rds.amazonaws.com",
    port=5432, dbname="postgres", user="postgres",
    password=getpass("Senha do banco: "),
    options="-c search_path=universidade",
)

def mostrar(titulo, id_turma=None):
    print(f"\n--- {titulo} ---")
    with con, con.cursor() as cur:
        if id_turma is None:
            cur.execute("SELECT id_turma, mat_professor FROM leciona "
                        "ORDER BY id_turma, mat_professor")
        else:
            cur.execute("SELECT id_turma, mat_professor FROM leciona "
                        "WHERE id_turma = %s ORDER BY mat_professor", (id_turma,))
        linhas = cur.fetchall()
    if not linhas:
        print("(nenhum registro)")
    for l in linhas:
        print(l)

def criar():
    id_turma = int(input("ID da turma (precisa existir): ").strip())
    mat = input("Matricula do professor (precisa existir): ").strip()
    mostrar("ANTES", id_turma)
    try:
        with con, con.cursor() as cur:
            cur.execute("INSERT INTO leciona (id_turma, mat_professor) VALUES (%s, %s)",
                        (id_turma, mat))
        print("Inserido com sucesso.")
    except psycopg2.Error as e:
        print("Erro:", e.pgerror or e)
    mostrar("DEPOIS", id_turma)

def ler():
    id_turma = input("ID da turma (vazio = listar todas): ").strip()
    mostrar("LEITURA", int(id_turma) if id_turma else None)

def atualizar():
    id_turma = int(input("ID da turma: ").strip())
    mat_atual = input("Professor atual (matricula): ").strip()
    mat_novo = input("Novo professor (matricula): ").strip()
    mostrar("ANTES", id_turma)
    try:
        with con, con.cursor() as cur:
            cur.execute("UPDATE leciona SET mat_professor = %s "
                        "WHERE id_turma = %s AND mat_professor = %s",
                        (mat_novo, id_turma, mat_atual))
            print(f"{cur.rowcount} linha(s) alterada(s).")
    except psycopg2.Error as e:
        print("Erro:", e.pgerror or e)
    mostrar("DEPOIS", id_turma)

def remover():
    id_turma = int(input("ID da turma: ").strip())
    mat = input("Matricula do professor: ").strip()
    mostrar("ANTES", id_turma)
    try:
        with con, con.cursor() as cur:
            cur.execute("DELETE FROM leciona WHERE id_turma = %s AND mat_professor = %s",
                        (id_turma, mat))
            print(f"{cur.rowcount} linha(s) removida(s).")
    except psycopg2.Error as e:
        print("Erro:", e.pgerror or e)
    mostrar("DEPOIS", id_turma)

def menu():
    opcoes = {"1": criar, "2": ler, "3": atualizar, "4": remover}
    while True:
        print("\n=== CRUD LECIONA ===")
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