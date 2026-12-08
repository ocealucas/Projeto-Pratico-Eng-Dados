# Projeto-Pratico-Eng-Dados

# Trabalho Prático de Engenharia de Dados

**Disciplina:** Engenharia de Dados
**Professor:** André Britto de Carvalho
**Grupo:** Lucas André Mendonça Océa e Victor Gabriel Gomes Oliveira

Este repositório contém as **Partes 1 e 2** do trabalho prático: aplicações de CRUD sobre um banco relacional (PostgreSQL) e um banco não relacional (MongoDB), ambos hospedados na AWS, a partir do esquema `universidade` trabalhado em aula.

---

## Sumário

- [Visão geral](#visão-geral)
- [Tecnologias](#tecnologias)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Parte 1 – CRUD Relacional](#parte-1--crud-relacional)
- [Parte 2 – Modelagem e CRUD NoSQL](#parte-2--modelagem-e-crud-nosql)
- [Como executar](#como-executar)
- [Demonstração dos efeitos no banco](#demonstração-dos-efeitos-no-banco)

---

## Visão geral

| Parte | Banco | Hospedagem | Entidades do CRUD |
|------|-------|-----------|-------------------|
| 1 | PostgreSQL | AWS RDS | `usuario`, `professor`, `leciona`, `turma` |
| 2 | MongoDB | AWS (EC2 / DocumentDB) | `usuario`, `estudante`, `vinculo`, `curso` |

Ambos os bancos contêm **todas** as tabelas/estruturas do esquema `universidade`; o CRUD é implementado apenas para as entidades listadas acima.

---

## Tecnologias

- **Linguagem/framework:** Python 3.12 + psycopg2 / pymongo
- **SGBD relacional:** PostgreSQL (AWS RDS)
- **SGBD NoSQL:** MongoDB (AWS)
- **Versionamento:** Git / GitHub

---

## Estrutura do repositório

```
.
├── parte1_relacional/
│   ├── sql/universidade.sql      # script do esquema + dados originais
│   ├── db.py                     # conexão com o PostgreSQL
│   ├── crud_usuario.py
│   ├── crud_professor.py
│   ├── crud_leciona.py
│   └── crud_turma.py
├── parte2_nosql/
│   ├── modelagem.md              # projeto lógico e decisões de mapeamento
│   ├── migracao.py               # carga das tabelas relacionais no MongoDB
│   ├── validators/               # JSON Schema de cada coleção
│   ├── db.py                     # conexão com o MongoDB
│   ├── crud_usuario.py
│   ├── crud_estudante.py
│   ├── crud_vinculo.py
│   └── crud_curso.py
├── docs/prints/                  # evidências do efeito de cada operação
├── .env.example
└── README.md
```

---

## Parte 1 – CRUD Relacional

Programa que se comunica com o PostgreSQL hospedado na AWS e executa operações de manipulação de dados.

### Operações implementadas

Para cada tabela (`usuario`, `professor`, `leciona`, `turma`):

| Operação | SQL | Descrição |
|---------|-----|-----------|
| Create | `INSERT` | Insere um novo registro |
| Read | `SELECT` | Lista todos / busca por chave |
| Update | `UPDATE` | Altera atributos de um registro existente |
| Delete | `DELETE` | Remove um registro pela chave primária |

### Restrições respeitadas

As restrições já são garantidas pelo próprio SGBD (PK, FK, `NOT NULL`, `CHECK`). A aplicação trata os erros retornados (ex.: violação de chave estrangeira ao remover um `professor` referenciado em `leciona`).

---

## Parte 2 – Modelagem e CRUD NoSQL

### 2.1 Pesquisa e escolha do SGBD

Foram estudadas as principais famílias de bancos NoSQL:

| Modelo | Exemplos | Característica |
|-------|----------|----------------|
| Chave-valor | Redis, DynamoDB | Acesso rápido por chave, sem estrutura interna |
| Documento | **MongoDB**, CouchDB | Documentos JSON/BSON flexíveis e aninháveis |
| Colunar | Cassandra, HBase | Otimizado para grandes volumes e escrita distribuída |
| Grafo | Neo4j | Foco em relacionamentos |

**SGBD escolhido:** MongoDB (exigido pela disciplina), modelo orientado a documentos.

### 2.2 Projeto lógico – mapeamento relacional → MongoDB

Todas as tabelas do script `universidade` foram representadas como coleções. Critérios utilizados:

- **Referência** (armazenar o `_id` de outro documento): quando a entidade é acessada de forma independente ou o relacionamento é N:N / tem alta cardinalidade.
- **Embutimento** (documento aninhado): quando os dados são sempre lidos juntos e pertencem a um único "pai" (relação 1:1 ou 1:poucos).

| Tabela relacional | Coleção MongoDB | Estratégia |
|------------------|-----------------|-----------|
| `usuario` | `usuarios` | Coleção própria |
| `estudante` | `estudantes` | Referência a `usuarios` |
| `curso` | `cursos` | Coleção própria |
| `vinculo` | `vinculos` | Referências a `estudantes` e `cursos` |
| _[demais tabelas]_ | _[...]_ | _[...]_ |

> Detalhamento completo em [`parte2_nosql/modelagem.md`](parte2_nosql/modelagem.md).

### 2.3 Garantia das restrições

| Restrição | Como é garantida no MongoDB |
|----------|------------------------------|
| **Chave** (PK / UNIQUE) | `_id` ou índice `unique` (`createIndex({campo: 1}, {unique: true})`) |
| **Not null** | `required` no `$jsonSchema` da coleção |
| **Domínio** | `bsonType`, `enum`, `minimum`/`maximum`, `pattern` no `$jsonSchema` |
| **Integridade referencial** | Não é nativa: verificada na aplicação antes de inserir/atualizar (existência do documento referenciado) e antes de remover (bloqueio ou remoção em cascata) |

Exemplo de validador:

```js
db.createCollection("usuarios", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["login", "nome"],
      properties: {
        login: { bsonType: "string" },
        nome:  { bsonType: "string" }
      }
    }
  }
});
db.usuarios.createIndex({ login: 1 }, { unique: true });
```

### 2.4 CRUD NoSQL

Para cada coleção (`usuarios`, `estudantes`, `vinculos`, `cursos`):

| Operação | Método MongoDB |
|---------|----------------|
| Create | `insertOne` / `insertMany` |
| Read | `find` / `findOne` |
| Update | `updateOne` |
| Delete | `deleteOne` |

---

## Como executar

1. Clonar o repositório:
   ```bash
   git clone https://github.com/<usuario>/<repositorio>.git
   cd <repositorio>
   ```
2. Instalar dependências:
   ```bash
   pip install -r requirements.txt
   ```
3. Copiar `.env.example` para `.env` e preencher as credenciais da AWS:
   ```env
   PG_HOST=<endpoint-rds>
   PG_PORT=5432
   PG_DB=universidade
   PG_USER=<usuario>
   PG_PASSWORD=<senha>

   MONGO_URI=mongodb://<usuario>:<senha>@<host>:27017/universidade
   ```
4. Executar:
   ```bash
   python parte1_relacional/main.py   # CRUD PostgreSQL
   python parte2_nosql/migracao.py    # carga do esquema no MongoDB
   python parte2_nosql/main.py        # CRUD MongoDB
   ```

---

## Demonstração dos efeitos no banco

Para cada método é exibido o estado do banco **antes** e **depois** da operação. As evidências estão em [`docs/prints/`](docs/prints/).

| Operação | Evidência |
|---------|-----------|
| Insert usuário (PostgreSQL) | `docs/prints/p1_insert_usuario.png` |
| Update turma (PostgreSQL) | `docs/prints/p1_update_turma.png` |
| Insert estudante (MongoDB) | `docs/prints/p2_insert_estudante.png` |
| Delete vínculo (MongoDB) | `docs/prints/p2_delete_vinculo.png` |
| _[...]_ | _[...]_ |

A avaliação final será feita por apresentação ao professor no fim do semestre.
