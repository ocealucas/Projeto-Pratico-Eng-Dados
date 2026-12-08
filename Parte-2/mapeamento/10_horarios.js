// Executar com: mongosh "mongodb://app_universidade:SENHA@IP:27017/universidade?authSource=universidade" --file ARQUIVO.js
db = db.getSiblingDB("universidade");

// Origem: universidade.horario  (PK id_horario SERIAL -> _id, gerado via contadores)
db.createCollection("horarios", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "dia", "slot"],
    properties: {
      _id: { bsonType: ["int", "long"], description: "id_horario" },
      dia: { bsonType: "string", maxLength: 15 },
      slot: { bsonType: ["int", "long"] }
    }
  }}
});
