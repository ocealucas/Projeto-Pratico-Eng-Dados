// Executar com: mongosh "mongodb://app_universidade:SENHA@IP:27017/universidade?authSource=universidade" --file ARQUIVO.js
db = db.getSiblingDB("universidade");

// Origem: universidade.semestre  (PK composta ano+semestre -> indice unico)
db.createCollection("semestres", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["ano", "semestre"],
    properties: {
      ano: { bsonType: ["int", "long"] },
      semestre: { bsonType: ["int", "long"] },
      data_inicio: { bsonType: ["date", "null"] },
      data_fom: { bsonType: ["date", "null"] }
    }
  }}
});
// CONSTRAINT pk_semestre PRIMARY KEY (ano, semestre)
db.semestres.createIndex({ ano: 1, semestre: 1 }, { unique: true, name: "pk_semestre" });
