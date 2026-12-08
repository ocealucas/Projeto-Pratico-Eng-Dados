import psycopg2
from getpass import getpass

con = psycopg2.connect(
    host="atividade2-engdados.cs0qspyuddja.us-east-1.rds.amazonaws.com",
    port=5432, dbname="postgres", user="postgres",
    password=getpass("Senha do banco: "),
    options="-c search_path=universidade",
)

def mostrar(titulo, cpf=None):
    """Mostra um usuario (se cpf informado) ou todos."""
    print(f"\n--- {titulo} ---")
    with con, con.cursor() as cur:
        if cpf is None:
            cur.execute("SELECT cpf, nome, data_nascimento, email, telefone, login "
                        "FROM usuario ORDER BY cpf")
        else:
            cur.execute("SELECT cpf, nome, data_nascimento, email, telefone, login "
                        "FROM usuario WHERE cpf = %s", (cpf,))
        linhas = cur.fetchall()
    if not linhas:
        print("(nenhum registro)")
    for l in linhas:
        print(l)

def lista(texto):
    """'a@x.com, b@x.com' -> ['a@x.com', 'b@x.com']; vazio -> None."""
    itens = [t.strip() for t in texto.split(",") if t.strip()]
    return itens or None

def criar():
    cpf = input("CPF (so numeros): ").strip()
    nome = input("Nome: ").strip()
    nasc = input("Data nascimento (AAAA-MM-DD, vazio = nenhuma): ").strip() or None
    email = lista(input("Emails (separados por virgula): "))
    tel = lista(input("Telefones (separados por virgula): "))
    login = input("Login: ").strip() or None
    senha = input("Senha: ").strip() or None
    mostrar("ANTES", cpf)
    try:
        with con, con.cursor() as cur:
            cur.execute(
                "INSERT INTO usuario (cpf, nome, data_nascimento, email, telefone, login, senha) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (cpf, nome, nasc, email, tel, login, senha))
        print("Inserido com sucesso.")
    except psycopg2.Error as e:
        print("Erro:", e.pgerror or e)
    mostrar("DEPOIS", cpf)

def ler():
    cpf = input("CPF (vazio = listar todos): ").strip()
    mostrar("LEITURA", cpf or None)

def atualizar():
    cpf = input("CPF do usuario a alterar: ").strip()
    mostrar("ANTES", cpf)
    novo_nome = input("Novo nome: ").strip()
    novos_emails = lista(input("Novos emails (separados por virgula): "))
    try:
        with con, con.cursor() as cur:
            cur.execute("UPDATE usuario SET nome = %s, email = %s WHERE cpf = %s",
                        (novo_nome, novos_emails, cpf))
            print(f"{cur.rowcount} linha(s) alterada(s).")
    except psycopg2.Error as e:
        print("Erro:", e.pgerror or e)
    mostrar("DEPOIS", cpf)

def remover():
    cpf = input("CPF do usuario a remover: ").strip()
    mostrar("ANTES", cpf)
    try:
        with con, con.cursor() as cur:
            cur.execute("DELETE FROM usuario WHERE cpf = %s", (cpf,))
            print(f"{cur.rowcount} linha(s) removida(s).")
    except psycopg2.Error as e:
        print("Erro:", e.pgerror or e)
    mostrar("DEPOIS", cpf)

def menu():
    opcoes = {"1": criar, "2": ler, "3": atualizar, "4": remover}
    while True:
        print("\n=== CRUD USUARIO ===")
        print("1 - Inserir   2 - Ler   3 - Atualizar   4 - Remover   0 - Sair")
        op = input("Escolha: ").strip()
        if op == "0":
            break
        opcoes.get(op, lambda: print("Opcao invalida."))()
    con.close()

menu()