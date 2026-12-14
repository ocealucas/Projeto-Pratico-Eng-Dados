# CRUD MongoDB – Trabalho Prático de Engenharia de Dados (Parte 2)

CRUD de **usuário**, **estudante**, **vínculo** e **curso** sobre o banco `universidade`
no MongoDB hospedado na AWS (EC2).

## Como rodar
```bash
pip install -r requirements.txt
cp _.env.example .env     # preencha MONGO_URI com o IP público da EC2 e a senha
python main.py
```
Pré-requisito: coleções criadas com os scripts `../mapeamento/01_*.js ... 13_*.js` (executar com `mongosh`).

## Estrutura
| Arquivo | Conteúdo |
|---|---|
| `conexao.py` | Conexão com a AWS (`MONGO_URI`), tradução de erros, contadores (SERIAL) |
| `usuario.py` | CRUD da coleção `usuarios` |
| `curso.py` | CRUD da coleção `cursos` |
| `estudante.py` | CRUD da coleção `estudantes` |
| `vinculo.py` | CRUD do array `vinculos` embutido em `estudantes` |
| `main.py` | Menu interativo; mostra o documento antes/depois de cada operação |

## Como as restrições do esquema relacional são garantidas
| Restrição | Onde |
|---|---|
| PK, UNIQUE (login, cpf, uq_curso) | `_id` e índices únicos (criados nos scripts `.js`) |
| NOT NULL, domínios, enums, CHECK | `$jsonSchema` das coleções |
| FK na inserção/atualização | Aplicação: `existe(...)` antes de gravar (cpf, curso, estudante) |
| `ON DELETE SET NULL` | Aplicação: `update_many` colocando `null` nos campos referenciantes |
| `ON DELETE CASCADE` (cursa) | Aplicação: `delete_many` em `matriculas` ao remover estudante |
| SERIAL | Coleção `contadores` + `find_one_and_update` com `$inc` |

### Efeito de cada DELETE
| Operação | Efeito |
|---|---|
| `deletar_usuario` | `professores.cpf` e `estudantes.cpf` viram `null` |
| `deletar_curso` | `vinculos[].curso` vira `null` nos estudantes afetados |
| `deletar_estudante` | Remove `matriculas` (CASCADE); vínculos e planos saem junto (embutidos) |
| `deletar_vinculo` | Remove o item do array (nenhuma coleção o referencia) |

## Limitações (para discutir no relatório)
- **Sem transações multi-documento** em MongoDB standalone: as operações de exclusão com
  vários passos são executadas em ordem segura, mas não são atômicas.
- **ON UPDATE CASCADE** não é implementado: `_id` é imutável no MongoDB, então chaves
  primárias (cpf, matrícula, idCurso, id_vinculo) não são editáveis.
- No relacional, `vinculo` pode ficar órfão após apagar o estudante (SET NULL). Embutido,
  ele é removido junto com o estudante.
