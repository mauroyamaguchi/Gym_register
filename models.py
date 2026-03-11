from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Workout(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    data = db.Column(db.Date, default=datetime.utcnow)
    tipo = db.Column(db.String(20), nullable=False)
    nome_exercicio = db.Column(db.String(100))
    realizado = db.Column(db.Boolean, default=False)
    repeticoes = db.Column(db.Integer)
    peso = db.Column(db.Float)
    duracao_minutos = db.Column(db.Float)
    distancia_km = db.Column(db.Float)
    calorias = db.Column(db.Integer)
    velocidade_kmh = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    series = db.relationship('WorkoutSeries', backref='workout', lazy=True, cascade='all, delete-orphan')


class WorkoutSeries(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey('workout.id'), nullable=False)
    serie_numero = db.Column(db.Integer, nullable=False)
    repeticoes = db.Column(db.Integer)
    peso = db.Column(db.Float)
