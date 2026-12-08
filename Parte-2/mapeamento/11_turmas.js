// Executar com: mongosh "mongodb://app_universidade:SENHA@IP:27017/universidade?authSource=universidade" --file ARQUIVO.js
db = db.getSiblingDB("universidade");

// Origem: universidade.turma (PK id_turma -> _id, via contadores)
//         + leciona   (embutido em professores[])
//         + alocacao  (embutido em alocacoes[])
// Referencias: cod_disc -> disciplinas._id | (ano, semestre) -> semestres
//              professores[] -> professores._id | alocacoes[].id_horario -> horarios._id | alocacoes[].id_sala -> salas._id
db.createCollection("turmas", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "cod_disc"],
    properties: {
      _id: { bsonType: ["int", "long"], description: "id_turma" },
      cod_disc: { bsonType: "string", maxLength: 8 },
      numero: { bsonType: ["int", "long", "null"] },
      ano: { bsonType: ["int", "long", "null"] },
      semestre: { bsonType: ["int", "long", "null"] },
      professores: {
        bsonType: "array",
        uniqueItems: true,
        items: { bsonType: "string", maxLength: 7 }
      },
      alocacoes: {
        bsonType: "array",
        uniqueItems: true,
        items: {
          bsonType: "object",
          required: ["id_horario"],
          properties: {
            id_horario: { bsonType: ["int", "long"] },
            id_sala: { bsonType: ["int", "long", "null"] }
          }
        }
      }
    }
  }}
});
// CONSTRAINT uq_turma UNIQUE(cod_disc, numero, semestre, ano)
db.turmas.createIndex({ cod_disc: 1, numero: 1, semestre: 1, ano: 1 }, { unique: true, name: "uq_turma" });
// CONSTRAINT uq_alocacao UNIQUE(id_horario, id_sala): mesma sala no mesmo horario so uma vez
db.turmas.createIndex(
  { "alocacoes.id_horario": 1, "alocacoes.id_sala": 1 },
  { unique: true, name: "uq_alocacao", partialFilterExpression: { "alocacoes.id_sala": { $type: ["int", "long"] } } }
);
// ATENCAO: pk_alocacao (id_turma, id_horario) = nao repetir id_horario dentro de alocacoes[]: validar na aplicacao.
