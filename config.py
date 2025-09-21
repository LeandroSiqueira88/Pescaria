class Config:
    SECRET_KEY = 'sua_chave_secreta_aqui'  # Altere para uma chave segura
    SQLALCHEMY_DATABASE_URI = 'mysql+mysqlconnector://root:123456@localhost/pescaria_db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False