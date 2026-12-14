# Trabalho Prático de Engenharia de Dados

**Disciplina:** Engenharia de Dados
**Professor:** André Britto de Carvalho
**Grupo:** Lucas André Mendonça Océa e Victor Gabriel Gomes Oliveira

Este repositório contém as **Partes 1 e 2** do trabalho prático: aplicações de CRUD em Python sobre um banco relacional (PostgreSQL, AWS RDS) e um banco não relacional (MongoDB, AWS EC2), a partir do esquema `universidade` trabalhado em aula.

---

## Sumário

- [Visão geral](#visão-geral)
- [Tecnologias](#tecnologias)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Parte 1 – CRUD Relacional](#parte-1--crud-relacional)
- [Parte 2 – Modelagem e CRUD NoSQL](#parte-2--modelagem-e-crud-nosql)
- [Demonstração](#demonstração)
- [Declaração de Uso de Inteligência Artificial](#declaração-de-uso-de-inteligência-artificial)

---

## Visão geral

| Parte | Banco | Hospedagem | Entidades do CRUD |
|------|-------|-----------|-------------------|
| 1 | PostgreSQL | AWS RDS | `usuario`, `professor`, `leciona`, `turma` |
| 2 | MongoDB | AWS EC2 | `usuario`, `estudante`, `vinculo`, `curso` |

O esquema `universidade` tem 16 tabelas no PostgreSQL. Na Parte 2, todas elas foram mapeadas para coleções MongoDB (12 coleções, mais uma coleção auxiliar de contadores), mas o CRUD é implementado apenas para as entidades listadas acima.

---

## Tecnologias

- **Linguagem:** Python 3
- **Bibliotecas:** `psycopg2-binary` (Parte 1), `pymongo` e `python-dotenv` (Parte 2)
- **SGBD relacional:** PostgreSQL no AWS RDS
- **SGBD NoSQL:** MongoDB em instância AWS EC2
- **Versionamento:** Git / GitHub

---

## Estrutura do repositório

```
.
├── Parte-1/
│   ├── README.md
│   ├── universidade-dump-engdados.sql   # esquema + dados originais (16 tabelas)
│   ├── criar_tabelas.py                 # executa o dump no PostgreSQL
│   ├── conferir.py                      # conta as linhas das 4 tabelas do CRUD
│   ├── crud_usuario.py
│   ├── crud_professor.py
│   ├── crud_turma.py
│   ├── crud_leciona.py
│   └── crud_parte1_completo_comprimido.mp4
├── Parte-2/
│   ├── mapeamento/                      # scripts mongosh que criam as coleções (01 a 13)
│   ├── jsonschemas/                     # versão alternativa dos esquemas (ver nota abaixo)
│   ├── crud/
│   │   ├── README.md
│   │   ├── main.py                      # menu interativo
│   │   ├── conexao.py                   # conexão, tradução de erros, contadores
│   │   ├── usuario.py
│   │   ├── estudante.py
│   │   ├── vinculo.py
│   │   ├── curso.py
│   │   ├── requirements.txt
│   │   ├── _.env.example                # copiar para .env
│   │   └── _.gitignore
│   └── crud-parte-2_comprimido.mp4
└── README.md
```

---

## Parte 1 – CRUD Relacional

Programas de terminal que se conectam ao PostgreSQL no AWS RDS e executam operações de manipulação de dados. Cada tabela tem seu próprio script, com um menu interativo.

### Operações implementadas

Para cada tabela (`usuario`, `professor`, `leciona`, `turma`):

| Operação | SQL | Descrição |
|---------|-----|-----------|
| Create | `INSERT` | Insere um novo registro |
| Read | `SELECT` | Lista todos / busca por chave |
| Update | `UPDATE` | Altera atributos de um registro existente |
| Delete | `DELETE` | Remove um registro pela chave primária |

Em cada operação o programa mostra o estado do registro **antes** e **depois**.

### Restrições respeitadas

As restrições (PK, FK, `NOT NULL`, `CHECK`, `UNIQUE`) são garantidas pelo próprio SGBD. A aplicação exibe o erro retornado pelo banco quando uma restrição é violada (por exemplo, remover um `professor` referenciado em `leciona`).

### Como executar

```bash
cd Parte-1
pip install psycopg2-binary
python criar_tabelas.py     # apenas na primeira vez: cria o schema e carrega os dados
python crud_usuario.py      # ou crud_professor.py, crud_turma.py, crud_leciona.py
```

A senha do banco é solicitada a cada execução e não fica no código. Mais detalhes em [`Parte-1/README.md`](Parte-1/README.md).

---

## Parte 2 – Modelagem e CRUD NoSQL

### 2.1 SGBD escolhido

Foram consideradas as principais famílias de bancos NoSQL:

| Modelo | Exemplos | Característica |
|-------|----------|----------------|
| Chave-valor | Redis, DynamoDB | Acesso rápido por chave, sem estrutura interna |
| Documento | **MongoDB**, CouchDB | Documentos JSON/BSON flexíveis e aninháveis |
| Colunar | Cassandra, HBase | Otimizado para grandes volumes e escrita distribuída |
| Grafo | Neo4j | Foco em relacionamentos |

**SGBD escolhido:** MongoDB (modelo orientado a documentos), hospedado em uma instância EC2 da AWS.

### 2.2 Projeto lógico – mapeamento relacional → MongoDB

Critérios utilizados:

- **Referência** (guardar a chave de outro documento): quando a entidade é acessada de forma independente.
- **Embutimento** (documento ou array aninhado): quando os dados pertencem a um único "pai" e são lidos junto com ele.

| Tabela relacional | Coleção MongoDB | Estratégia |
|------------------|-----------------|-----------|
| `usuario` | `usuarios` | Coleção própria (`_id` = cpf) |
| `professor` | `professores` | Referencia `usuarios` (cpf) e `departamentos` |
| `departamento` | `departamentos` | Coleção própria |
| `curso` | `cursos` | Coleção própria (`_id` gerado por contador) |
| `estudante` | `estudantes` | Referencia `usuarios` (cpf) |
| `vinculo` | `estudantes.vinculos[]` | **Embutido** em `estudantes`; referencia `cursos` |
| `plano` | `estudantes.planos[]` | **Embutido** em `estudantes`; referencia `projetos` e `professores` |
| `projeto` | `projetos` | Coleção própria |
| `disciplina` | `disciplinas` | Referencia `disciplinas` (pré-requisito) e `departamentos` |
| `semestre` | `semestres` | Coleção própria (índice único em ano + semestre) |
| `sala` | `salas` | Coleção própria (`_id` gerado por contador) |
| `horario` | `horarios` | Coleção própria (`_id` gerado por contador) |
| `turma` | `turmas` | Referencia `disciplinas` e `semestres` |
| `leciona` | `turmas.professores[]` | **Embutido** em `turmas` (lista de matrículas de professores) |
| `alocacao` | `turmas.alocacoes[]` | **Embutido** em `turmas`; referencia `horarios` e `salas` |
| `cursa` | `matriculas` | Coleção própria; referencia `estudantes` e `turmas` |
| _(sem equivalente)_ | `contadores` | Substitui o `SERIAL` do PostgreSQL |

Os scripts de criação das coleções (validadores, índices e comentários sobre a origem de cada campo) estão em [`Parte-2/mapeamento/`](Parte-2/mapeamento/), numerados de `01` a `13`.

> **Nota:** a pasta `Parte-2/jsonschemas/` contém uma versão alternativa dos esquemas, com uma coleção por tabela e nomes de campos iguais aos do relacional (por exemplo `Usuario_cpf`). O modelo efetivamente usado pelo CRUD é o de `mapeamento/`.

### 2.3 Garantia das restrições

| Restrição | Como é garantida no MongoDB |
|----------|------------------------------|
| **Chave** (PK / UNIQUE) | `_id` e índices `unique` (alguns com `partialFilterExpression`, para ignorar valores nulos) |
| **Not null / domínio** | `required`, `bsonType`, `enum`, `maxLength` etc. no `$jsonSchema` da coleção |
| **Integridade referencial** | Não é nativa: a aplicação verifica a existência do documento referenciado antes de gravar |
| **`ON DELETE SET NULL`** | Aplicação: `update_many` colocando `null` nos campos que referenciam o documento removido |
| **`ON DELETE CASCADE`** | Aplicação: `delete_many` (por exemplo, remover `matriculas` ao excluir um estudante) |
| **`SERIAL`** | Coleção `contadores` com `find_one_and_update` e `$inc` |

Exemplo real (`mapeamento/05_estudantes.js`): unicidade do CPF, ignorando documentos sem CPF.

```js
db.estudantes.createIndex(
  { cpf: 1 },
  { unique: true, partialFilterExpression: { cpf: { $type: ["int", "long"] } } }
);
```

### 2.4 CRUD NoSQL

Para as entidades `usuario`, `estudante`, `vinculo` e `curso`:

| Operação | Método MongoDB |
|---------|----------------|
| Create | `insert_one` |
| Read | `find_one` / `find` |
| Update | `update_one` com `$set` |
| Delete | `delete_one` (mais os efeitos em cascata descritos acima) |

Como `vinculo` é embutido em `estudantes`, o CRUD de vínculo opera sobre o array `vinculos` do documento do estudante.

### Como executar

```bash
# 1. Criar as coleções (uma vez), a partir da pasta Parte-2/mapeamento
mongosh "mongodb://<usuario>:<senha>@<ip-da-ec2>:27017/universidade?authSource=universidade" --file 01_usuarios.js
# ... repetir para 02 até 13

# 2. Rodar o CRUD
cd Parte-2/crud
pip install -r requirements.txt
cp _.env.example .env        # preencher MONGO_URI com o IP público da EC2 e a senha
python main.py
```

Mais detalhes (efeito de cada `DELETE` e limitações) em [`Parte-2/crud/README.md`](Parte-2/crud/README.md).

---

## Demonstração

O funcionamento de cada CRUD, mostrando o estado do banco **antes** e **depois** de cada operação, está gravado em vídeo:

| Parte | Vídeo |
|------|-------|
| 1 – PostgreSQL | [`Parte-1/crud_parte1_completo_comprimido.mp4`](Parte-1/crud_parte1_completo_comprimido.mp4) |
| 2 – MongoDB | [`Parte-2/crud-parte-2_comprimido.mp4`](Parte-2/crud-parte-2_comprimido.mp4) |


## Declaração de uso de Inteligência Artificial

Utilizamos o assistente Claude (Anthropic) como apoio na elaboração deste trabalho, nas seguintes atividades: redação e organização do relatório / revisão do README do repositório / explicação de conceitos de MongoDB / edição de código. As decisões de projeto e a execução e o teste do CRUD foram realizados pelo grupo. Revisamos o conteúdo gerado antes da entrega e assumimos a responsabilidade por ele.
