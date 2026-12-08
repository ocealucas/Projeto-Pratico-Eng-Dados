// Executar com: mongosh "mongodb://app_universidade:SENHA@IP:27017/universidade?authSource=universidade" --file ARQUIVO.js
db = db.getSiblingDB("universidade");

// Origem: universidade.estudante (PK mat_estudante -> _id)
//         + vinculo  (embutido em vinculos[])
//         + plano    (embutido em planos[])
// Referencias: cpf -> usuarios._id | vinculos[].curso -> cursos._id
//              planos[].id_projeto -> projetos._id | planos[].mat_professor -> professores._id
db.createCollection("estudantes", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id"],
    properties: {
      _id: { bsonType: "string", maxLength: 7, description: "mat_estudante (dominio matricula)" },
      cpf: { bsonType: ["long", "int", "null"] },
      MC: { bsonType: ["number", "null"] },
      ano_ingresso: { bsonType: ["int", "long", "null"] },
      vinculos: {
        bsonType: "array",
        items: {
          bsonType: "object",
          required: ["id_vinculo"],
          properties: {
            id_vinculo: { bsonType: ["int", "long"], description: "idVinculo (SERIAL)" },
            curso: { bsonType: ["int", "long", "null"] },
            data_entrada: { bsonType: ["date", "null"] },
            status: { bsonType: ["string", "null"], enum: ["Ativo", "Cancelada", "Formando", "Graduado", null] },
            data_saida: { bsonType: ["date", "null"] }
          }
        }
      },
      planos: {
        bsonType: "array",
        items: {
          bsonType: "object",
          required: ["ano"],
          properties: {
            ano: { bsonType: ["int", "long"] },
            id_projeto: { bsonType: ["int", "long", "null"] },
            mat_professor: { bsonType: ["string", "null"], maxLength: 7 }
          }
        }
      }
    }
  }}
});
// CONSTRAINT uq_cpf UNIQUE(cpf)
db.estudantes.createIndex({ cpf: 1 }, { unique: true, partialFilterExpression: { cpf: { $type: ["int", "long"] } } });
// id_vinculo unico entre todos os estudantes (indice multikey)
db.estudantes.createIndex({ "vinculos.id_vinculo": 1 }, { unique: true, partialFilterExpression: { "vinculos.id_vinculo": { $exists: true } } });
// ATENCAO: a PK de plano (mat_estudante, ano) e a unicidade de ano dentro de planos[]
// nao podem ser garantidas por indice (e dentro do mesmo documento): validar na aplicacao.
