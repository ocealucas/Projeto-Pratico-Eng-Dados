# Trabalho Prático de Engenharia de Dados: Parte 1 (CRUD Relacional)

CRUD em PostgreSQL (AWS RDS) para as tabelas `usuario`, `professor`, `turma` e `leciona` do esquema `universidade`.

Disciplina: Engenharia de Dados. Professor: André Britto de Carvalho.

## Requisitos

- Python 3
- Biblioteca `psycopg2`:

```
pip install psycopg2-binary
```

## Arquivos

| Arquivo | Descrição |
|---|---|
| `crud_usuario.py` | CRUD de `usuario` |
| `crud_professor.py` | CRUD de `professor` |
| `crud_turma.py` | CRUD de `turma` |
| `crud_leciona.py` | CRUD de `leciona` |
| `criar_tabelas.py` | Executa o dump no banco (cria o schema e carrega os dados). Rodar uma vez |
| `conferir.py` | Conta as linhas das quatro tabelas |
| `universidade-dump-engdados.sql` | Script do esquema `universidade` com os dados originais |

## Como executar

Cada script abre um menu no terminal e pede a senha do banco (digitada sem aparecer na tela):

```
python crud_usuario.py
```

Menu: `1` Inserir, `2` Ler, `3` Atualizar, `4` Remover, `0` Sair.

Em cada operação o programa mostra o estado do registro **antes** e **depois**, e exibe o erro do banco quando uma restrição é violada (chave duplicada, chave estrangeira, etc.).

## Banco de dados

- SGBD: PostgreSQL no AWS RDS (instância `atividade2-engdados`, região `us-east-1`)
- Banco: `postgres`, schema: `universidade` (16 tabelas)
- Conexão com `options="-c search_path=universidade"`

## Ordem recomendada (chaves estrangeiras)

1. `usuario`
2. `professor` (o CPF precisa existir em `usuario`)
3. `turma`
4. `leciona` (precisa de turma e professor existentes)

## Observações

- A senha não fica no código: solicitada a cada execução, sem ficar gravada em arquivo.
- As quatro tabelas do CRUD são as que o enunciado pede; as demais 12 tabelas do esquema existem no banco, mas não têm CRUD.
- Demonstração em vídeo: `crud_parte1_completo_comprimido.mp4`.
