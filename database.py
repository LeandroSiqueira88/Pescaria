from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

# Tabela de associação para o relacionamento entre peixes e materiais
especie_material = db.Table('especie_material',
    db.Column('especie_id', db.Integer, db.ForeignKey('especies_peixes.id'), primary_key=True),
    db.Column('material_id', db.Integer, db.ForeignKey('materiais_pesca.id'), primary_key=True)
)

# Tabela de associação para o relacionamento entre peixes e locais
especie_local = db.Table('especie_local',
    db.Column('especie_id', db.Integer, db.ForeignKey('especies_peixes.id'), primary_key=True),
    db.Column('local_id', db.Integer, db.ForeignKey('locais_pesca.id'), primary_key=True)
)

class Usuario(db.Model, UserMixin):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(255), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    dicas = db.relationship('Dica', backref='autor', lazy=True)
    capturas = db.relationship('Captura', backref='pescador', lazy=True)
    locais = db.relationship('LocaisPesca', backref='autor', lazy=True)

class EspeciePeixe(db.Model):
    __tablename__ = 'especies_peixes'
    id = db.Column(db.Integer, primary_key=True)
    nome_comum = db.Column(db.String(255), nullable=False)
    nome_cientifico = db.Column(db.String(255))
    foto_url = db.Column(db.String(255))
    habitat = db.Column(db.String(255))
    periodo_atividade = db.Column(db.String(255))
    tamanho_medio = db.Column(db.String(255))
    
    materiais = db.relationship('MateriaisPesca', secondary=especie_material, lazy='subquery',
                                backref=db.backref('especies', lazy=True))
    locais = db.relationship('LocaisPesca', secondary=especie_local, lazy='subquery',
                             backref=db.backref('especies', lazy=True))
    capturas = db.relationship('Captura', backref='especie', lazy=True)

class LocaisPesca(db.Model):
    __tablename__ = 'locais_pesca'
    id = db.Column(db.Integer, primary_key=True)
    nome_local = db.Column(db.String(100), nullable=False)
    coordenadas_gps = db.Column(db.String(50))
    condicoes_ambientais = db.Column(db.String(200))
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=True)
    status = db.Column(db.String(20), default='pendente', nullable=False)

class MateriaisPesca(db.Model):
    __tablename__ = 'materiais_pesca'
    id = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(db.String(255), nullable=False)
    linha_recomendada = db.Column(db.String(255))
    iscas_naturais = db.Column(db.Text)
    iscas_artificiais = db.Column(db.Text)
    tecnicas_pesca = db.Column(db.Text)

class Dica(db.Model):
    __tablename__ = 'dicas'
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    dica = db.Column(db.Text)
    data_criacao = db.Column(db.TIMESTAMP, default=db.func.current_timestamp())

class Captura(db.Model):
    __tablename__ = 'capturas'
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    especie_id = db.Column(db.Integer, db.ForeignKey('especies_peixes.id'), nullable=False)
    tamanho = db.Column(db.String(255))
    data_captura = db.Column(db.TIMESTAMP, default=db.func.current_timestamp())
    
    imagem_url = db.Column(db.String(255))
    descricao = db.Column(db.Text)
    coordenadas_gps = db.Column(db.String(255))