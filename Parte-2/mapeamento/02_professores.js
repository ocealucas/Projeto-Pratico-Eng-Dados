// Executar com: mongosh "mongodb://app_universidade:SENHA@IP:27017/universidade?authSource=universidade" --file ARQUIVO.js
db = db.getSiblingDB("universidade");

// Origem: universidade.professor  (PK mat_professor -> _id)
// Referencias: cpf -> usuarios._id | departamento -> departamentos._id
db.createCollection("professores", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id"],
    properties: {
      _id: { bsonType: "string", maxLength: 7, description: "mat_professor (dominio matricula)" },
      cpf: { bsonType: ["long", "int", "null"] },
      departamento: { bsonType: ["string", "null"], maxLength: 5 },
      formacao: { bsonType: ["string", "null"], enum: ["Graduação", "Especialização", "Mestrado", "Doutorado", null] },
      data_admissao: { bsonType: ["date", "null"] },
      tipo_jornada_trabalho: { bsonType: ["string", "null"], enum: ["20h", "40h", "DE", null] },
      salario: { bsonType: ["number", "null"] }
    }
  }}
});
// UNIQUE(cpf)
db.professores.createIndex({ cpf: 1 }, { unique: true, partialFilterExpression: { cpf: { $type: ["int", "long"] } } });
