// Executar com: mongosh "mongodb://app_universidade:SENHA@IP:27017/universidade?authSource=universidade" --file ARQUIVO.js
db = db.getSiblingDB("universidade");

// Origem: universidade.cursa  (PK composta mat_estudante+id_turma -> indice unico)
// Referencias: mat_estudante -> estudantes._id | id_turma -> turmas._id
db.createCollection("matriculas", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["mat_estudante", "id_turma"],
    properties: {
      mat_estudante: { bsonType: "string", maxLength: 7 },
      id_turma: { bsonType: ["int", "long"] },
      nota: { bsonType: ["number", "null"] }
    }
  }}
});
// CONSTRAINT pk_cursa PRIMARY KEY(mat_estudante, id_turma)
db.matriculas.createIndex({ mat_estudante: 1, id_turma: 1 }, { unique: true, name: "pk_cursa" });
// Apoio ao ETL (agregar notas por turma)
db.matriculas.createIndex({ id_turma: 1 });
