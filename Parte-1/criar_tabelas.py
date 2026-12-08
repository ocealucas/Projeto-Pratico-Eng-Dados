import getpass
import psycopg2

senha = getpass.getpass("Senha do banco: ")

with open("universidade-dump-engdados.sql", encoding="utf-8") as f:
    script = f.read()

# A primeira linha do script apaga o schema; ele ainda não existe, então usamos IF EXISTS
script = script.replace(
    "DROP SCHEMA universidade CASCADE;",
    "DROP SCHEMA IF EXISTS universidade CASCADE;",
)

con = psycopg2.connect(
    host="atividade2-engdados.cs0qspyuddja.us-east-1.rds.amazonaws.com",
    port=5432,
    dbname="postgres",
    user="postgres",
    password=senha,
    connect_timeout=10,
)

try:
    with con.cursor() as cur:
        cur.execute(script)
    con.commit()
    print("Script executado com sucesso!")
except Exception as e:
    con.rollback()
    print("Erro, nada foi alterado:", e)
finally:
    con.close()