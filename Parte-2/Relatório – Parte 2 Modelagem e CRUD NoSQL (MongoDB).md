# Relatório – Parte 2: Modelagem e CRUD NoSQL (MongoDB)

**Disciplina:** Engenharia de Dados\
**Professor:** André Britto de Carvalho\
**Grupo:** Lucas André Mendonça Océa e Victor Gabriel Gomes Oliveira\
**Repositório:** https://github.com/ocealucas/Projeto-Pratico-Eng-Dados

## 1. Introdução

Na Parte 1 do trabalho, manipulamos o esquema `universidade` em um banco relacional (PostgreSQL, AWS RDS). Nesta Parte 2, levamos o mesmo esquema para um banco NoSQL. Seguimos quatro etapas: (i) pesquisamos as famílias de bancos NoSQL e escolhemos o SGBD; (ii) elaboramos o projeto lógico, decidindo como cada tabela seria representada; (iii) definimos como as restrições do esquema relacional seriam garantidas no novo modelo; e (iv) implementamos um CRUD para as entidades `usuario`, `estudante`, `vinculo` e `curso`.

O SGBD que usamos foi o **MongoDB**, hospedado em uma instância **EC2 da AWS**. Escrevemos a aplicação de CRUD em Python, com a biblioteca `pymongo`, como um menu interativo no terminal.

## 2. Pesquisa e escolha do SGBD

Pesquisamos as quatro famílias de bancos NoSQL, divididas de acordo com o modelo de dados, e avaliamos cada uma para o esquema `universidade`:

| Modelo | Exemplos | Característica principal | Adequação ao esquema `universidade` |
| --- | --- | --- | --- |
| Chave-valor | Redis, DynamoDB | Acesso muito rápido por chave; o valor é opaco para o banco | Baixa: o esquema exige consultas por vários atributos e validação de campos |
| Documento | **MongoDB**, CouchDB | Documentos JSON/BSON flexíveis, com objetos e arrays aninhados | Alta: permite embutir entidades dependentes e validar a estrutura |
| Colunar | Cassandra, HBase | Otimizado para grandes volumes e escrita distribuída | Baixa: nosso esquema é pequeno e relacional, sem necessidade de escala massiva |
| Grafo | Neo4j | Foco em relacionamentos e travessias | Média: há muitas chaves estrangeiras, mas nossas consultas não são travessias |

A disciplina exige o **MongoDB**, e ao compará-lo com as demais famílias concluímos que ele atende bem ao nosso caso, por quatro motivos:

- O modelo de documentos nos permite representar, em um único documento, entidades que no relacional ficam em tabelas separadas (por exemplo, o estudante e seus vínculos).
- O mecanismo de validação `$jsonSchema` nos permite expressar, por coleção, campos obrigatórios, tipos, enumerações e limites numéricos.
- Os índices únicos (inclusive parciais) nos permitem reproduzir as restrições `UNIQUE` e as chaves primárias compostas.
- O driver `pymongo` se integra bem ao Python, a mesma linguagem da Parte 1, o que nos permitiu manter a estrutura de menu e a exibição do estado do banco antes e depois de cada operação.

Instalamos o banco em uma instância EC2, e a aplicação se conecta a ele por uma URI definida em um arquivo `.env`, com autenticação por usuário e senha.

## 3. Projeto lógico: do modelo relacional ao MongoDB

### 3.1 Critérios de mapeamento

No relacional, as relações entre entidades são expressas por chaves estrangeiras e recuperadas com junções (`JOIN`). O MongoDB não tem junções nativas equivalentes no uso cotidiano, então desenhamos os documentos levando em conta como os dados são lidos. Usamos duas estratégias:

- **Referência:** o documento guarda a chave (`_id`) de outro documento. Usamos quando a entidade referenciada tem vida própria e é acessada de forma independente, ou quando o relacionamento é N:N.
- **Embutimento:** o dado fica dentro do documento “pai”, como objeto ou array. Usamos quando a entidade só existe em função de um pai, é sempre lida junto com ele e tem cardinalidade pequena (1:1 ou 1:poucos). Também verificamos que o documento não corre risco de ultrapassar o limite de 16 MB do MongoDB, o que não acontece nesses casos.

As chaves primárias das tabelas viraram o campo `_id` das coleções. Quando a chave primária é composta, criamos um índice único sobre os campos que a formam.

### 3.2 Resultado do mapeamento

Representamos as 16 tabelas do esquema relacional em **12 coleções**, mais uma coleção auxiliar (`contadores`) que substitui os `SERIAL` do PostgreSQL.

| Tabela relacional | Coleção / local no MongoDB | Estratégia | Justificativa |
| --- | --- | --- | --- |
| `usuario` | `usuarios` (`_id` = cpf) | Coleção própria | Entidade independente, referenciada por professores e estudantes. Os campos multivalorados `email` e `telefone` viraram arrays. |
| `professor` | `professores` (`_id` = mat\_professor) | Coleção própria | Referencia `usuarios` (cpf) e `departamentos`. |
| `departamento` | `departamentos` (`_id` = cod\_depto) | Coleção própria | Referenciado por professores e disciplinas; o campo `chefe` referencia `professores`. |
| `curso` | `cursos` (`_id` = idCurso) | Coleção própria | Acessado de forma independente; o `_id` é gerado por contador. |
| `estudante` | `estudantes` (`_id` = mat\_estudante) | Coleção própria | Referencia `usuarios` (cpf). |
| `vinculo` | `estudantes.vinculos[]` | **Embutido** | Um vínculo só faz sentido para um estudante, e cada estudante tem poucos. Cada item referencia `cursos`. |
| `plano` | `estudantes.planos[]` | **Embutido** | Relação 1:poucos com o estudante, identificada por (estudante, ano). Referencia `projetos` e `professores`. |
| `projeto` | `projetos` | Coleção própria | Referenciado pelos planos. |
| `disciplina` | `disciplinas` (`_id` = cod\_disc) | Coleção própria | Referencia a si mesma (pré-requisito) e `departamentos`. |
| `semestre` | `semestres` | Coleção própria | Chave composta (ano, semestre), garantida por índice único. |
| `sala` | `salas` | Coleção própria | Entidade independente; `_id` gerado por contador. |
| `horario` | `horarios` | Coleção própria | Entidade independente; `_id` gerado por contador. |
| `turma` | `turmas` (`_id` = id\_turma) | Coleção própria | Referencia `disciplinas` e `semestres`. |
| `leciona` | `turmas.professores[]` | **Embutido** | Relacionamento N:N entre turma e professor; como cada turma tem poucos professores, basta uma lista de matrículas dentro da turma. |
| `alocacao` | `turmas.alocacoes[]` | **Embutido** | Pares (horário, sala) pertencentes a uma turma; referenciam `horarios` e `salas`. |
| `cursa` | `matriculas` | Coleção própria | Relacionamento N:N entre estudante e turma, com atributo próprio (`nota`). Pode crescer muito, por isso não o embutimos. |
| *(sem equivalente)* | `contadores` | Coleção auxiliar | Substitui o `SERIAL` do PostgreSQL. |

### 3.3 Discussão das decisões de embutimento

A decisão mais importante foi a de `vinculo`, que está no escopo do CRUD. No relacional, `vinculo` é uma tabela com chave primária própria (`idVinculo`) e uma chave estrangeira opcional para `estudante`. No nosso modelo, ele vive dentro do documento do estudante:

```json
{
  "_id": "2020001",
  "cpf": 12345678901,
  "MC": 8.5,
  "ano_ingresso": 2020,
  "vinculos": [
    { "id_vinculo": 17, "curso": 3, "data_entrada": "2020-03-01", "status": "Ativo" }
  ],
  "planos": []
}
```

**Vantagens:** ao ler um estudante, seus vínculos e planos vêm juntos, sem consulta adicional; a remoção do estudante elimina automaticamente seus vínculos e planos; e podemos atualizar o estudante e seus vínculos em uma única operação atômica sobre um documento.

**Desvantagens:** consultas que partem do vínculo (por exemplo, “todos os vínculos de um curso”) exigem buscar dentro de arrays, e a unicidade do identificador do vínculo entre todos os estudantes precisa de um índice multichave. Além disso, o modelo relacional permitia um vínculo “órfão” (sem estudante, por causa do `ON DELETE SET NULL`), o que deixa de ser possível quando o vínculo é embutido. Aceitamos essa diferença e a documentamos na seção 7.

Já `matriculas` (tabela `cursa`) mantivemos como coleção própria, porque cada estudante pode cursar dezenas de turmas ao longo do curso e cada turma tem dezenas de estudantes. Embutir esse relacionamento em qualquer um dos lados faria o documento crescer sem controle e dificultaria as consultas pelo outro lado.

## 4. Garantia das restrições

O PostgreSQL impõe restrições de forma declarativa (chaves, `NOT NULL`, `CHECK`, `UNIQUE`, chaves estrangeiras e ações referenciais). No MongoDB, parte delas pode ser declarada na coleção e parte precisou ser garantida pela nossa aplicação.

| Restrição relacional | Como garantimos no MongoDB | Onde |
| --- | --- | --- |
| Chave primária | Campo `_id` (único por definição) ou índice único, no caso de chaves compostas | Scripts `mapeamento/*.js` |
| `UNIQUE` | Índice `unique`. Nos campos que aceitam nulo (`login`, `cpf`), usamos `partialFilterExpression` para que vários documentos sem valor não colidam | Scripts `mapeamento/*.js` |
| `NOT NULL` | `required` no `$jsonSchema` | Scripts `mapeamento/*.js` |
| Domínio e tipo | `bsonType`, `maxLength` e `enum` no `$jsonSchema` (por exemplo, o domínio `matricula` virou `string` com `maxLength: 7`) | Scripts `mapeamento/*.js` |
| `CHECK` | `minimum`/`maximum` no `$jsonSchema` (por exemplo, créditos entre 1 e 11; orçamento maior que 0) | Scripts `mapeamento/*.js` |
| Chave estrangeira (inserção/atualização) | A função `existe()` consulta a coleção referenciada antes de gravar | Aplicação (`conexao.py` e módulos do CRUD) |
| `ON DELETE SET NULL` | `update_many` que grava `null` nos documentos que referenciavam o removido | Aplicação |
| `ON DELETE CASCADE` | `delete_many` sobre os documentos dependentes | Aplicação |
| `SERIAL` | Coleção `contadores` com `find_one_and_update` e `$inc` | Aplicação |

### 4.1 Exemplos

**Unicidade com nulos.** No PostgreSQL, uma coluna `UNIQUE` aceita vários valores `NULL`. No MongoDB, um índice único comum trata a ausência do campo como um valor, e só um documento poderia ficar sem ele. Por isso o índice de `cpf` em `estudantes` é parcial:

```js
db.estudantes.createIndex(
  { cpf: 1 },
  { unique: true, partialFilterExpression: { cpf: { $type: ["int", "long"] } } }
);
```

**Validação de domínio.** A coleção `cursos` só aceita os valores permitidos para turno, grau e nível, e impõe a restrição `uq_curso` (nome, turno, campus, nível):

```js
turno: { bsonType: "string", enum: ["Matutino", "Vespertino", "Noturno", "Turno Indefinido"] },
nivel: { bsonType: ["string", "null"], enum: ["Graduação", "Mestrado", "Doutorado", "Lato", null] }
// ...
db.cursos.createIndex({ nome: 1, turno: 1, campus: 1, nivel: 1 }, { unique: true, name: "uq_curso" });
```

**Geração de identificadores.** O `idCurso` e o `id_vinculo` eram `SERIAL` no relacional. Na aplicação, a função `proximo_id()` incrementa atomicamente um contador na coleção `contadores`. Após a carga dos dados, `sincronizar_contadores()` ajusta cada contador para o maior identificador já existente, evitando colisões.

### 4.2 Tradução de erros

Convertemos os erros do MongoDB em mensagens legíveis com a função `traduz_erros()`, que captura duas situações: violação de índice único (`DuplicateKeyError`) e rejeição pelo `$jsonSchema` (código de erro 121). Nos dois casos lançamos uma exceção `IntegridadeError`, tratada pelo menu, o que reproduz a experiência da Parte 1, na qual o programa exibia o erro do banco.

## 5. Implementação do CRUD

### 5.1 Organização do código

| Arquivo | Conteúdo |
| --- | --- |
| `conexao.py` | Conexão com o MongoDB (`MONGO_URI`), tradução de erros, função `existe()`, conversão de datas e contadores |
| `usuario.py` | CRUD da coleção `usuarios` |
| `curso.py` | CRUD da coleção `cursos` |
| `estudante.py` | CRUD da coleção `estudantes` |
| `vinculo.py` | CRUD do array `vinculos` embutido em `estudantes` |
| `main.py` | Menu interativo; mostra o documento **antes** e **depois** de cada operação |

Guardamos a senha e o endereço do banco no arquivo `.env`, que não é versionado.

### 5.2 Operações

| Operação | Método do `pymongo` | Observações |
| --- | --- | --- |
| Create | `insert_one` (ou `$push`, no caso do vínculo) | Validamos as chaves estrangeiras antes de gravar. O vínculo é inserido no array do estudante. |
| Read | `find_one` / `find` | A listagem tem limite padrão; os vínculos são “achatados” para exibir a matrícula do estudante junto. |
| Update | `update_one` com `$set` | Só aceitamos campos editáveis; as chaves primárias não podem ser alteradas. Os vínculos usam o operador posicional (`vinculos.$.campo`). |
| Delete | `delete_one`, `$pull`, mais ações em outras coleções | Ver seção 5.3. |

### 5.3 Efeito de cada remoção

Reproduzimos na aplicação as ações referenciais que o PostgreSQL executa automaticamente:

| Operação | Efeito no banco |
| --- | --- |
| `deletar_usuario` | `professores.cpf` e `estudantes.cpf` dos documentos que referenciavam o usuário passam a `null` (`ON DELETE SET NULL`). |
| `deletar_curso` | O campo `vinculos[].curso` dos estudantes afetados passa a `null`, usando `array_filters` (`ON DELETE SET NULL`). |
| `deletar_estudante` | As `matriculas` do estudante são removidas (`ON DELETE CASCADE`). Vínculos e planos saem junto, por estarem embutidos. |
| `deletar_vinculo` | O item é removido do array com `$pull`. Nenhuma coleção referencia o vínculo. |

Para cada exclusão, o programa exibe um resumo dos efeitos (por exemplo, quantas matrículas foram removidas), de modo que conseguimos acompanhar o que mudou nas outras coleções.

## 6. Demonstração

Gravamos o funcionamento do CRUD no vídeo `Parte-2/crud-parte-2_comprimido.mp4`, disponível no repositório. Nele, cada operação mostra o estado do documento antes e depois, incluindo os casos de erro (chave duplicada, chave estrangeira inexistente e valor fora do domínio).

## 7. Limitações e diferenças em relação ao modelo relacional

- **Sem transações multidocumento.** O MongoDB em instância única (standalone) não oferece transações envolvendo vários documentos. Executamos as exclusões com vários passos (como `deletar_estudante`) em uma ordem segura, mas elas não são atômicas: uma falha no meio do processo poderia deixar o banco parcialmente alterado. Um conjunto de réplicas permitiria o uso de transações.
- **Sem `ON UPDATE CASCADE`.** O `_id` é imutável no MongoDB, então as chaves primárias (cpf, matrícula, `idCurso`, `id_vinculo`) não podem ser editadas, e o nosso CRUD recusa essa operação. No relacional, alterar uma chave propagava a mudança às tabelas dependentes.
- **Integridade referencial na aplicação.** O banco não verifica as chaves estrangeiras. Qualquer programa que escreva diretamente no MongoDB, sem passar pelo nosso CRUD, pode criar referências inválidas.
- **Vínculo não pode ficar órfão.** No relacional, remover um estudante deixava seus vínculos com `mat_estudante` nulo. Com o vínculo embutido, ele é removido junto com o estudante.
- **Unicidade dentro de arrays.** A chave primária de `plano` (estudante, ano) e a de `alocacao` (turma, horário) exigem que o ano ou o horário não se repita dentro do mesmo array. Índices únicos do MongoDB não garantem unicidade entre elementos do mesmo documento, então essa verificação precisa ser feita na aplicação.
- **Consultas a partir do dado embutido.** Perguntas que partem do vínculo, do plano ou da alocação (e não do estudante ou da turma) são mais custosas do que no relacional.

## 8. Conclusão

Representamos o esquema `universidade` no MongoDB com 12 coleções e uma coleção de contadores, combinando referências (para entidades independentes e relacionamentos N:N) e embutimento (para `vinculo`, `plano`, `leciona` e `alocacao`). Reproduzimos as restrições do relacional em duas camadas: no próprio banco, por meio de `$jsonSchema` e índices únicos (incluindo parciais), e na aplicação, para o que o MongoDB não faz sozinho, como integridade referencial, ações em cascata e geração de identificadores.

Vimos que o modelo de documentos favorece leituras centradas em uma entidade e simplifica a remoção de dados dependentes, mas transfere para a aplicação responsabilidades que o banco relacional assume. Também ficou claro que a escolha entre referenciar e embutir depende dos padrões de acesso: o embutimento de `vinculo` facilita as consultas por estudante, enquanto o relacionamento `cursa` precisou continuar separado por causa do seu crescimento.

## 9. Declaração de uso de ferramentas de IA

Utilizamos o assistente Claude (Anthropic) como apoio na redação deste relatório. Revisamos o conteúdo antes da entrega.
