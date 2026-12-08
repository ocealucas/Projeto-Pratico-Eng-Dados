import psycopg2
from getpass import getpass

con = psycopg2.connect(
    host="atividade2-engdados.cs0qspyuddja.us-east-1.rds.amazonaws.com",
    port=5432, dbname="postgres", user="postgres",
    password= input("Senha do banco: "),
    options="-c search_path=universidade",
)
with con, con.cursor() as cur:
    for tabela in ("usuario", "professor", "turma", "leciona"):
        cur.execute(f"SELECT COUNT(*) FROM {tabela}")
        print(f"{tabela} -> {cur.fetchone()[0]} linhas")
con.close()