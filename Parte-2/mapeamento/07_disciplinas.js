// Executar com: mongosh "mongodb://app_universidade:SENHA@IP:27017/universidade?authSource=universidade" --file ARQUIVO.js
db = db.getSiblingDB("universidade");

// Origem: universidade.disciplina  (PK cod_disc -> _id)
// Referencias: pre_req -> disciplinas._id | depto_responsavel -> departamentos._id
db.createCollection("disciplinas", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "nome"],
    properties: {
      _id: { bsonType: "string", maxLength: 8, description: "cod_disc" },
      nome: { bsonType: "string", maxLength: 40 },
      pre_req: { bsonType: ["string", "null"], maxLength: 8 },
      // CHECK (1 <= creditos AND creditos < 12)
      creditos: { bsonType: ["int", "long", "null"], minimum: 1, maximum: 11 },
      depto_responsavel: { bsonType: ["string", "null"], maxLength: 5 }
    }
  }}
});
