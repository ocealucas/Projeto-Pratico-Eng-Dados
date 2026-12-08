// Executar com: mongosh "mongodb://app_universidade:SENHA@IP:27017/universidade?authSource=universidade" --file ARQUIVO.js
db = db.getSiblingDB("universidade");

// Origem: universidade.sala  (PK id_sala SERIAL -> _id, gerado via contadores)
db.createCollection("salas", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id"],
    properties: {
      _id: { bsonType: ["int", "long"], description: "id_sala" },
      descricao: { bsonType: ["string", "null"] }
    }
  }}
});
