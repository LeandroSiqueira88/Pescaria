# app.py

from flask import Flask
from flask_login import LoginManager
from config import Config
from database import db, Usuario
from routes.main_routes import main_bp
from routes.auth_routes import auth_bp
from flask_migrate import Migrate  # Importe a classe Migrate

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
migrate = Migrate(app, db)  # Inicialize o objeto Migrate e associe-o ao app e ao db

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

# Registra os blueprints das rotas
app.register_blueprint(main_bp)
app.register_blueprint(auth_bp, url_prefix='/auth')

# As tabelas serão criadas pela migração, então esta linha não é mais necessária
# with app.app_context():
#     db.create_all()

if __name__ == '__main__':
    app.run(debug=True)