// Executar com: mongosh "mongodb://app_universidade:SENHA@IP:27017/universidade?authSource=universidade" --file ARQUIVO.js
db = db.getSiblingDB("universidade");

// Substitui SERIAL / SEQUENCE do PostgreSQL.
// Uso na aplicacao:
//   db.contadores.findOneAndUpdate({ _id: "cursos" }, { $inc: { seq: 1 } }, { returnDocument: "after" }).seq
db.createCollection("contadores", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "seq"],
    properties: {
      _id: { bsonType: "string" },
      seq: { bsonType: ["int", "long"], minimum: 0 }
    }
  }}
});
db.contadores.insertMany([
  { _id: "cursos", seq: 0 },
  { _id: "vinculos", seq: 0 },
  { _id: "turmas", seq: 0 },
  { _id: "salas", seq: 0 },
  { _id: "horarios", seq: 0 }
]);
// DEPOIS DA MIGRACAO: ajustar cada seq para o maior id migrado, por exemplo:
//   db.contadores.updateOne({ _id: "cursos" }, { $set: { seq: db.cursos.find().sort({ _id: -1 }).limit(1).next()._id } })
