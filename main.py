from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Configuración de la base de datos
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///peliculas.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class Pelicula(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(100), nullable=False)
    genero = db.Column(db.String(50), nullable=False)
    calificacion = db.Column(db.Float, nullable=False)
    
    def to_dict(self):
        return {
            "id": self.id,
            "titulo": self.titulo,
            "genero": self.genero,
            "calificacion": self.calificacion
        }


@app.route("/")
def home():
    return jsonify({"message": "API de Gestión de Películas v1.0"})

@app.route("/peliculas", methods=["GET"])
def get_peliculas():
    peliculas = Pelicula.query.all()
    return jsonify({
        "status": "success",
        "data": [p.to_dict() for p in peliculas]
    })


@app.route("/peliculas/<int:id>", methods=["GET"])
def get_pelicula(id):
    p = Pelicula.query.get(id)
    if p:
        return jsonify({"status": "success", "data": p.to_dict()})
    else:
        
        return jsonify({
            "status": "error", 
            "error": {"code": "NOT_FOUND", "message": "Pelicula no encontrada"}
        }), 404

@app.route("/peliculas", methods=["POST"])
def add_pelicula():
    data = request.get_json()
    try:
        nueva = Pelicula(
            titulo=data["titulo"],
            genero=data["genero"],
            calificacion=data["calificacion"]
        )
        db.session.add(nueva)
        db.session.commit()
        return jsonify({"status": "success", "data": nueva.to_dict()}), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

@app.route("/peliculas/<int:id>", methods=["PUT"])
def update_pelicula(id):
    data = request.get_json()
    p = Pelicula.query.get(id)
    if p:
        p.titulo = data.get("titulo", p.titulo)
        p.genero = data.get("genero", p.genero)
        p.calificacion = data.get("calificacion", p.calificacion)
        db.session.commit()
        return jsonify({"status": "success", "data": p.to_dict()})
    return jsonify({"status": "error", "message": "No existe para actualizar"}), 404

@app.route("/peliculas/<int:id>", methods=["DELETE"])
def delete_pelicula(id):
    p = Pelicula.query.get(id)
    if p:
        db.session.delete(p)
        db.session.commit()
        return jsonify({"status": "success", "message": "Pelicula eliminada"})
    return jsonify({"status": "error", "message": "No existe para eliminar"}), 404

if __name__ == "__main__":
    with app.app_context():
        db.create_all() 
    app.run(debug=True)