from flask import Flask, flash, redirect, render_template, request, url_for
from flask_session import Session

from src.core import database
from src.core import auth #VIncular auth con sus rutas
from src.web.config import config
from src.web.handlers import errorHandler
from src.web.handlers.auth import is_authenticated
from src.web.handlers.auth import check_permission as check
from src.web.controllers.auth import auth_bp
from src.web.controllers.sitios import bp as sitios_bp
from src.web.controllers.FlagsController import bp_flags
from src.web.controllers.TagsController import bp_tags
from src.web.controllers.exporterController import bp as bp_exp
from src.web.controllers.reseñaController import bp_reseñas
from src.core.flags.AdminFlags import obtener_flag_por_nombre
from src.core.board.enums import FlagEstado
from src.web.controllers.usuarios import usuarios_bp
from src.web.controllers.historial import bp_historial
from src.core.bcrypt import bcrypt
from src.web.storage import storage
from src.web.api.usuario import bp_user_api
from src.web.api.sitios import bp_portal_api
from src.web.api.resenas import bp_resenas_api
from src.web.api.auth import bp_auth_api
from flask_cors import CORS
from flask_jwt_extended import JWTManager

import os

session = Session()

def create_app(env="development", static_folder="../../static"):
    """Función de fábrica para crear y configurar la aplicación Flask."""

    app = Flask(__name__, static_folder=static_folder)
    app.config.from_object(config[env])

    os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

    # Initialize database
    database.init_app(app)
    # Initialize session
    session.init_app(app)
    # Initialize bcrypt
    bcrypt.init_app(app)
    # Initialize storage
    storage.init_app(app)
    
    # Configurar CORS correctamente para JWT con cookies
    CORS(app, 
         origins=[
             'http://localhost:5173',
             'http://localhost:5174', 
             'http://localhost:4173',
             'http://localhost:3000',
             'https://admin-grupo30.proyecto2025.linti.unlp.edu.ar',
             'https://grupo30.proyecto2025.linti.unlp.edu.ar',
             f'{app.config["FRONTEND_URL"]}'
         ],
         supports_credentials=True,
         allow_headers=['Content-Type', 'Authorization'],
         methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])
    
    # Configurar el JWTManager
    jwt = JWTManager(app)

    @app.before_request
    def check_maintenance():
        """Hook que se ejecuta antes de cada request para verificar el modo mantenimiento."""
        # Importaciones locales para evitar ciclos
        
        
        # Rutas que están exentas del modo mantenimiento
        exempt_routes = ['/flags', '/auth/', '/static', '/api']
        
        # Verificar si la ruta actual está exenta
        for exempt_route in exempt_routes:
            if request.path.startswith(exempt_route):
                return None
        
        # Verificar si la flag de mantenimiento del admin está activada
        flag_mantenimiento_admin = obtener_flag_por_nombre("modo_mantenimiento_admin")
        if flag_mantenimiento_admin and flag_mantenimiento_admin.estado == FlagEstado.ON:
            flash(flag_mantenimiento_admin.mensaje_mantenimiento, 'warning')
            return redirect(url_for("auth.login"))
        return None

    @app.route("/")
    def home():
        """Ruta principal que renderiza la página de inicio del panel de administración."""
        return render_template("home.html")
       
    # Registrar Blueprints de la API primero
    app.register_blueprint(bp_user_api)
    app.register_blueprint(bp_portal_api)
    app.register_blueprint(bp_resenas_api)
    app.register_blueprint(bp_auth_api)

    # Registrar Blueprints de la aplicación de administración
    app.register_blueprint(sitios_bp)
    app.register_blueprint(bp_flags)
    app.register_blueprint(usuarios_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(bp_historial)
    app.register_blueprint(bp_exp)
    app.register_blueprint(bp_reseñas)
    app.register_blueprint(bp_tags)
    # register global functions
    app.jinja_env.globals['is_authenticated'] = is_authenticated
    app.jinja_env.globals['check'] = check

    # register commands
    @app.cli.command("reset-db")
    def reset_db():
        """Comando CLI para reiniciar la base de datos."""
        from src.core import database
        database.reset_db(app)

    @app.cli.command("seed-db")
    def seed_db():
        """Comando CLI para poblar la base de datos con datos iniciales."""
        from src.core import seeds
        with app.app_context():
            seeds.run()

    app.register_error_handler(404, errorHandler.not_found)
    app.register_error_handler(401, errorHandler.unauthorized)
    app.register_error_handler(500, errorHandler.internal_server_error)

    return app