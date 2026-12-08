import psycopg2
from getpass import getpass

con = psycopg2.connect(
    host="atividade2-engdados.cs0qspyuddja.us-east-1.rds.amazonaws.com",
    port=5432, dbname="postgres", user="postgres",
    password=getpass("Senha do banco: "),
    options="-c search_path=universidade",
)

COLUNAS = ("mat_professor, cpf, departamento, formacao, "
           "data_admissao, tipo_jornada_trabalho, salario")

def mostrar(titulo, mat=None):
    print(f"\n--- {titulo} ---")
    with con, con.cursor() as cur:
        if mat is None:
            cur.execute(f"SELECT {COLUNAS} FROM professor ORDER BY mat_professor")
        else:
            cur.execute(f"SELECT {COLUNAS} FROM professor WHERE mat_professor = %s", (mat,))
        linhas = cur.fetchall()
    if not linhas:
        print("(nenhum registro)")
    for l in linhas:
        print(l)

def mostrar_enums():
    with con, con.cursor() as cur:
        cur.execute("""
            SELECT t.typname, string_agg(e.enumlabel, ', ' ORDER BY e.enumsortorder)
            FROM pg_enum e
            JOIN pg_type t ON t.oid = e.enumtypid
            JOIN pg_namespace n ON n.oid = t.typnamespace
            WHERE n.nspname = 'universidade'
            GROUP BY t.typname
        """)
        print("Valores aceitos nos campos enum:")
        for nome, valores in cur.fetchall():
            print(f"  {nome}: {valores}")

def criar():
    mostrar_enums()
    mat = input("Matricula (ex: P999): ").strip()
    cpf = input("CPF (precisa existir em usuario): ").strip() or None
    depto = input("Departamento (ex: DCOMP): ").strip() or None
    formacao = input("Formacao: ").strip() or None
    admissao = input("Data admissao (AAAA-MM-DD, vazio = nenhuma): ").strip() or None
    jornada = input("Tipo de jornada: ").strip() or None
    salario = input("Salario: ").strip()
    salario = float(salario) if salario else None
    mostrar("ANTES", mat)
    try:
        with con, con.cursor() as cur:
            cur.execute(
                "INSERT INTO professor (mat_professor, cpf, departamento, formacao, "
                "data_admissao, tipo_jornada_trabalho, salario) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (mat, cpf, depto, formacao, admissao, jornada, salario))
        print("Inserido com sucesso.")
    except psycopg2.Error as e:
        print("Erro:", e.pgerror or e)
    mostrar("DEPOIS", mat)

def ler():
    mat = input("Matricula (vazio = listar todos): ").strip()
    mostrar("LEITURA", mat or None)

def atualizar():
    mat = input("Matricula do professor a alterar: ").strip()
    mostrar("ANTES", mat)
    novo_salario = input("Novo salario: ").strip()
    novo_salario = float(novo_salario) if novo_salario else None
    nova_jornada = input("Nova jornada (ex: 20h ou 40h): ").strip() or None
    try:
        with con, con.cursor() as cur:
            cur.execute("UPDATE professor SET salario = %s, tipo_jornada_trabalho = %s "
                        "WHERE mat_professor = %s",
                        (novo_salario, nova_jornada, mat))
            print(f"{cur.rowcount} linha(s) alterada(s).")
    except psycopg2.Error as e:
        print("Erro:", e.pgerror or e)
    mostrar("DEPOIS", mat)

def remover():
    mat = input("Matricula do professor a remover: ").strip()
    mostrar("ANTES", mat)
    try:
        with con, con.cursor() as cur:
            cur.execute("DELETE FROM professor WHERE mat_professor = %s", (mat,))
            print(f"{cur.rowcount} linha(s) removida(s).")
    except psycopg2.Error as e:
        print("Erro:", e.pgerror or e)
    mostrar("DEPOIS", mat)

def menu():
    opcoes = {"1": criar, "2": ler, "3": atualizar, "4": remover}
    while True:
        print("\n=== CRUD PROFESSOR ===")
        print("1 - Inserir   2 - Ler   3 - Atualizar   4 - Remover   0 - Sair")
        op = input("Escolha: ").strip()
        if op == "0":
            break
        opcoes.get(op, lambda: print("Opcao invalida."))()
    con.close()

menu()