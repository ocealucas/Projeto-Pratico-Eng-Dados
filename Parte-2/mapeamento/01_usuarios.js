// Executar com: mongosh "mongodb://app_universidade:SENHA@IP:27017/universidade?authSource=universidade" --file ARQUIVO.js
db = db.getSiblingDB("universidade");

// Origem: universidade.usuario  (PK cpf -> _id)
db.createCollection("usuarios", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "nome"],
    properties: {
      _id: { bsonType: ["long", "int"], description: "cpf (NUMERIC(13))" },
      nome: { bsonType: "string", maxLength: 100 },
      data_nascimento: { bsonType: ["date", "null"] },
      email: { bsonType: ["array", "null"], items: { bsonType: "string" } },
      telefone: { bsonType: ["array", "null"], items: { bsonType: "string" } },
      login: { bsonType: ["string", "null"], maxLength: 45 },
      senha: { bsonType: ["string", "null"], maxLength: 32 }
    }
  }}
});
// UNIQUE(login), permitindo vários NULL como no PostgreSQL
db.usuarios.createIndex({ login: 1 }, { unique: true, partialFilterExpression: { login: { $type: "string" } } });
