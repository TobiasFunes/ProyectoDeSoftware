from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    """Clase base declarativa para los modelos de SQLAlchemy."""
    pass

db = SQLAlchemy(model_class=Base)

def init_app(app):
    """Inicializa la extensión de SQLAlchemy con la aplicación Flask."""
    db.init_app(app)
    return db

def reset_db(app):
    """Elimina todas las tablas y las vuelve a crear. Ideal para un entorno de desarrollo o pruebas."""
    # asegurar que los modelos se importen usando la misma ruta de paquete
    import importlib
    importlib.import_module("src.core.board.sitios")
    importlib.import_module("src.core.board.flags")
    importlib.import_module("src.core.models.permisos")
    importlib.import_module("src.core.models.usuario")

    with app.app_context():
        Base.metadata.drop_all(bind=db.engine)
        Base.metadata.create_all(bind=db.engine)

    print("Database reset completed.")
