// Executar com: mongosh "mongodb://app_universidade:SENHA@IP:27017/universidade?authSource=universidade" --file ARQUIVO.js
db = db.getSiblingDB("universidade");

// Origem: universidade.projeto  (PK id_projeto -> _id)
db.createCollection("projetos", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id"],
    properties: {
      _id: { bsonType: ["int", "long"], description: "id_projeto" },
      descricao: { bsonType: ["string", "null"] }
    }
  }}
});
