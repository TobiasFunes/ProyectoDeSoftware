from dataclasses import dataclass
from flask import render_template

@dataclass
class HTTPError:
    code: int
    message: str
    description: str

def not_found(e):
    error = HTTPError(
        code=404,
        message="No encontrado",
        description="El recurso solicitado no fue encontrado."
    )
    return render_template("error.html", error=error), 404

def unauthorized(e):
    error = HTTPError(
        code=401,
        message="No autorizado",
        description="No tienes permiso para acceder a este recurso."
    )
    return render_template("error.html", error=error), 401

def internal_server_error(e):
    error = HTTPError(
        code=500,
        message="Error interno del servidor",
        description="Ocurrió un error inesperado."
    )
    return render_template("error.html", error=error), 500