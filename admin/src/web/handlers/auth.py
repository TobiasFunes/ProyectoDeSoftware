from functools import wraps
from flask import session, redirect, url_for, flash
from src.core import auth
from flask import abort

# Implementación provisoria para hacer funcionar todo,
# está sujeta a cambios posteriores

BYPASS_PERMISSIONS = False 

def is_authenticated():
    """Verifica si el usuario actual está autenticado revisando la sesión."""
    return session.get("user") is not None

def login_required(f):
    """Decorador que verifica si un usuario ha iniciado sesión. Si no, lo redirige a la página de login."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_authenticated():
            flash("Debes iniciar sesión para acceder a esta página.", "warning")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated_function

def check_permission(permission):
    """Verifica si el usuario actual tiene un permiso específico."""
    if BYPASS_PERMISSIONS:
        return True

    try:
        user_email = session.get("user")
        user = auth.find_user(user_email)
        permissions = auth.permissions(user)

        return user is not None and permission in permissions
    except Exception as e:
        # En caso de error interno (BD, etc.), no propagar la excepción desde aquí.
        # Devolver False hará que la ruta devuelva 403 en lugar de un 5xx inesperado.
        print(f"Warning: error comprobando permisos para {permission}: {e}")
        return False

def check(permission):
    """Decorador para proteger rutas que requieren un permiso específico."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if BYPASS_PERMISSIONS:
                return f(*args, **kwargs)
            if not check_permission(permission):
                return abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator