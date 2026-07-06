from src.core.database import db
from src.core.models.usuario import Usuario
from src.core.models.permisos import Rol, Permiso
from src.core.bcrypt import bcrypt

def permissions(user: Usuario):
    """
    Devuelve la lista de nombres de permisos para un usuario.
    Utiliza las relaciones de SQLAlchemy para navegar: Usuario -> Rol -> Permisos.
    """
    if user and user.rol:
        return [permiso.nombre for permiso in user.rol.permisos]
    return []

def list_users():
    """Devuelve una lista de todos los usuarios."""
    return db.session.query(Usuario).all()

def find_user(email: str):
    """Busca un usuario por su dirección de email."""
    user = db.session.query(Usuario).filter_by(email=email).first()
    return user

def find_user_by_id(user_id: int):
    """Busca un usuario por su ID."""
    user = db.session.query(Usuario).filter_by(id=user_id).first()
    return user

def check_user(email, password):
    """Verifica las credenciales de un usuario (email y contraseña)."""
    user = find_user(email)
    if user and bcrypt.check_password_hash(user.password, password):
        return user
    # Caso contrario no encontró un usuario
    return None

def create_user(**kwargs):
    """Crea un nuevo usuario en la base de datos."""
    hashed_pass = bcrypt.generate_password_hash(kwargs["password"]).decode('utf-8')
    kwargs["password"] = hashed_pass

    user = Usuario(**kwargs)
    db.session.add(user)
    db.session.commit()

    return user
