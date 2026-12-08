// Executar com: mongosh "mongodb://app_universidade:SENHA@IP:27017/universidade?authSource=universidade" --file ARQUIVO.js
db = db.getSiblingDB("universidade");

// Origem: universidade.curso  (PK idCurso SERIAL -> _id, gerado via contadores)
db.createCollection("cursos", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "nome", "turno"],
    properties: {
      _id: { bsonType: ["int", "long"], description: "idCurso" },
      nome: { bsonType: "string", maxLength: 100 },
      grau: { bsonType: ["string", "null"], enum: ["Bacharelado", "Licenciatura Plena", null] },
      turno: { bsonType: "string", enum: ["Matutino", "Vespertino", "Noturno", "Turno Indefinido"] },
      campus: { bsonType: ["string", "null"], maxLength: 100 },
      nivel: { bsonType: ["string", "null"], enum: ["Graduação", "Mestrado", "Doutorado", "Lato", null] }
    }
  }}
});
// CONSTRAINT uq_curso UNIQUE(nome, turno, campus, nivel)
db.cursos.createIndex({ nome: 1, turno: 1, campus: 1, nivel: 1 }, { unique: true, name: "uq_curso" });
