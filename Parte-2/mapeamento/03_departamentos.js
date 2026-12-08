// Executar com: mongosh "mongodb://app_universidade:SENHA@IP:27017/universidade?authSource=universidade" --file ARQUIVO.js
db = db.getSiblingDB("universidade");

// Origem: universidade.departamento  (PK cod_depto -> _id)
// Referencia: chefe -> professores._id
db.createCollection("departamentos", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "nome"],
    properties: {
      _id: { bsonType: "string", maxLength: 5, description: "cod_depto" },
      nome: { bsonType: "string", maxLength: 50 },
      chefe: { bsonType: ["string", "null"], maxLength: 7 },
      // CHECK (orcamento > 0)
      orcamento: { bsonType: ["number", "null"], minimum: 0, exclusiveMinimum: true },
      comissal: { bsonType: ["number", "null"] }
    }
  }}
});
