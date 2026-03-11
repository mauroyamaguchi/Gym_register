from flask import Flask, render_template, request, redirect, url_for
from config import Config
from models import db, Workout, WorkoutSeries
from datetime import datetime, timedelta

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    hoje = datetime.utcnow().date()
    inicio_semana = hoje - timedelta(days=hoje.weekday())
    
    workouts_semana = Workout.query.filter(
        Workout.data >= inicio_semana
    ).order_by(Workout.data.desc()).all()
    
    total_exercicios = sum(1 for w in workouts_semana if w.tipo == 'exercicio' and w.realizado)
    total_corridas = sum(1 for w in workouts_semana if w.tipo == 'corrida')
    
    ultimos_workouts = Workout.query.order_by(Workout.created_at.desc()).limit(5).all()
    
    return render_template('index.html', 
                         workouts=workouts_semana,
                         total_exercicios=total_exercicios,
                         total_corridas=total_corridas,
                         ultimos=ultimos_workouts)

@app.route('/novo', methods=['GET', 'POST'])
def novo_treino():
    if request.method == 'POST':
        tipo = request.form.get('tipo')
        
        workout = Workout(
            data=datetime.strptime(request.form.get('data'), '%Y-%m-%d').date(),
            tipo=tipo,
            nome_exercicio=request.form.get('nome_exercicio') if tipo == 'exercicio' else 'Esteira',
            realizado=True if tipo == 'exercicio' and request.form.get('realizado') else False,
            duracao_minutos=float(request.form.get('duracao', 0)) if request.form.get('duracao') else None,
            distancia_km=float(request.form.get('distancia', 0)) if request.form.get('distancia') else None,
            calorias=int(request.form.get('calorias', 0)) if request.form.get('calorias') else None,
            velocidade_kmh=float(request.form.get('velocidade', 0)) if request.form.get('velocidade') else None
        )
        
        db.session.add(workout)
        db.session.flush()
        
        if tipo == 'exercicio':
            num_series = int(request.form.get('num_series', 1))
            for i in range(1, num_series + 1):
                reps = request.form.get(f'reps_serie_{i}')
                peso = request.form.get(f'peso_serie_{i}')
                
                serie = WorkoutSeries(
                    workout_id=workout.id,
                    serie_numero=i,
                    repeticoes=int(reps) if reps else None,
                    peso=float(peso) if peso else None
                )
                db.session.add(serie)
        
        db.session.commit()
        return redirect(url_for('index'))
    
    return render_template('novo_treino.html')

@app.route('/historico')
def historico():
    data_inicio = request.args.get('data_inicio')
    data_fim = request.args.get('data_fim')
    
    query = Workout.query
    
    if data_inicio:
        query = query.filter(Workout.data >= datetime.strptime(data_inicio, '%Y-%m-%d').date())
    if data_fim:
        query = query.filter(Workout.data <= datetime.strptime(data_fim, '%Y-%m-%d').date())
    
    workouts = query.order_by(Workout.data.desc(), Workout.created_at.desc()).all()
    
    total_kg = 0
    total_duracao = 0
    total_distancia = 0
    total_calorias = 0
    velocidades = []
    
    for w in workouts:
        if w.tipo == 'exercicio':
            for s in w.series:
                if s.peso and s.repeticoes:
                    total_kg += s.peso * s.repeticoes
        else:
            if w.duracao_minutos:
                total_duracao += w.duracao_minutos
            if w.distancia_km:
                total_distancia += w.distancia_km
            if w.calorias:
                total_calorias += w.calorias
            if w.velocidade_kmh:
                velocidades.append(w.velocidade_kmh)
    
    velocidade_media = sum(velocidades) / len(velocidades) if velocidades else 0
    
    return render_template('historico.html', 
                         workouts=workouts,
                         total_kg=round(total_kg, 1),
                         total_duracao=round(total_duracao, 1),
                         total_distancia=round(total_distancia, 2),
                         total_calorias=total_calorias,
                         velocidade_media=round(velocidade_media, 1))

@app.route('/excluir/<int:id>')
def excluir(id):
    workout = Workout.query.get_or_404(id)
    db.session.delete(workout)
    db.session.commit()
    return redirect(url_for('historico'))

@app.route('/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    workout = Workout.query.get_or_404(id)
    
    if request.method == 'POST':
        workout.data = datetime.strptime(request.form.get('data'), '%Y-%m-%d').date()
        workout.tipo = request.form.get('tipo')
        
        if workout.tipo == 'exercicio':
            workout.nome_exercicio = request.form.get('nome_exercicio')
            workout.realizado = True if request.form.get('realizado') else False
            workout.duracao_minutos = None
            workout.distancia_km = None
            workout.calorias = None
            workout.velocidade_kmh = None
            
            for serie in workout.series:
                db.session.delete(serie)
            
            num_series = int(request.form.get('num_series', 1))
            for i in range(1, num_series + 1):
                reps = request.form.get(f'reps_serie_{i}')
                peso = request.form.get(f'peso_serie_{i}')
                
                serie = WorkoutSeries(
                    workout_id=workout.id,
                    serie_numero=i,
                    repeticoes=int(reps) if reps else None,
                    peso=float(peso) if peso else None
                )
                db.session.add(serie)
        else:
            workout.nome_exercicio = 'Esteira'
            workout.realizado = False
            workout.duracao_minutos = float(request.form.get('duracao', 0)) if request.form.get('duracao') else None
            workout.distancia_km = float(request.form.get('distancia', 0)) if request.form.get('distancia') else None
            workout.calorias = int(request.form.get('calorias', 0)) if request.form.get('calorias') else None
            workout.velocidade_kmh = float(request.form.get('velocidade', 0)) if request.form.get('velocidade') else None
            
            for serie in workout.series:
                db.session.delete(serie)
        
        db.session.commit()
        return redirect(url_for('historico'))
    
    series_dict = [{'serie_numero': s.serie_numero, 'repeticoes': s.repeticoes, 'peso': s.peso} for s in workout.series]
    return render_template('editar.html', workout=workout, series_dict=series_dict)

if __name__ == '__main__':
    app.run(debug=True)
