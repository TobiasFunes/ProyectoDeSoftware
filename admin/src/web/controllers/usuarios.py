from flask import Blueprint, render_template, request, redirect, url_for, flash
from src.core.database import db
from src.core.models.usuario import Usuario
from src.core.models.permisos import Rol
from src.core.validadores import validarUsuario
from src.core.bcrypt import bcrypt
from sqlalchemy.exc import IntegrityError
from src.web.handlers.auth import check, login_required

usuarios_bp = Blueprint("usuarios", __name__, url_prefix="/usuarios")


@usuarios_bp.route("/")
@login_required
def index():
    """Muestra la lista de usuarios con paginación y filtros."""
    page = int(request.args.get("page", 1))
    per_page = 25

    query = db.session.query(Usuario)

    # Filtros de busqueda
    email = request.args.get("email")
    if email:
        query = query.filter(Usuario.email.ilike(f"%{email}%"))

    activo = request.args.get("activo")
    if activo in ["SI", "NO"]:
        query = query.filter(Usuario.activo == (activo == "SI"))

    rol = request.args.get("rol")
    if rol:
        query = query.join(Rol).filter(Rol.nombre == rol)

    # Filtro Asc/Desc
    order = request.args.get("order", "desc")
    if order == "asc":
        query = query.order_by(Usuario.fecha_creacion.asc())
    else:
        query = query.order_by(Usuario.fecha_creacion.desc())


    total = query.count()
    usuarios = query.offset((page - 1) * per_page).limit(per_page).all()

    roles = db.session.query(Rol).all()
    return render_template(
        "usuarios/index.html",
        usuarios=usuarios,
        page=page,
        total=total,
        per_page=per_page,
        roles=roles
    )

@usuarios_bp.route("/nuevo", methods=["GET", "POST"])
@login_required
def nuevo():
    """Maneja la creación de un nuevo usuario (GET para el formulario, POST para el envío)."""
    roles = db.session.query(Rol).all()

    if request.method == "POST":
        data = request.form.to_dict()
        errors = validarUsuario(data, modo_edicion=False)

        # Validar si el email ya existe
        existing_user = db.session.query(Usuario).filter(Usuario.email == data["email"]).first()
        if existing_user:
            errors["email"] = "El email ya está registrado"

        if errors:
            return render_template(
                "usuarios/form.html",
                errors=errors,
                data=data,
                roles=roles,
                modo="crear"  # indicamos modo crear
            )

        hashed_pass = bcrypt.generate_password_hash(data["password"]).decode('utf-8')
        usuario = Usuario(
            email=data["email"],
            nombre=data["nombre"],
            apellido=data["apellido"],
            password=hashed_pass,
            activo=(data.get("activo") == "SI"),
            rol_id=int(data["role_id"]),
        )
        db.session.add(usuario)
        db.session.commit()

        flash("Usuario creado con éxito", "success")
        return redirect(url_for("usuarios.index"))

    return render_template("usuarios/form.html", roles=roles, modo="crear")


@usuarios_bp.route("/editar/<int:id>", methods=["GET", "POST"])
@login_required
def editar(id):
    """Maneja la edición de un usuario existente (GET para el formulario, POST para la actualización)."""
    usuario = db.session.query(Usuario).get(id)
    roles = db.session.query(Rol).all()

    if not usuario:
        flash("Usuario no encontrado", "error")
        return redirect(url_for("usuarios.index"))

    if request.method == "POST":
        data = request.form.to_dict()
        errors = validarUsuario(data, modo_edicion=True) 

        # Validar si el email ya existe en otro usuario
        existing_user = db.session.query(Usuario).filter(Usuario.email == data["email"], Usuario.id != id).first()
        if existing_user:
            errors["email"] = "El email ya está registrado"

        if errors:
            return render_template(
                "usuarios/form.html",
                errors=errors,
                data=data,
                roles=roles,
                usuario=usuario,
                modo="editar"  # indicamos modo editar
            )

        usuario.email = data["email"]
        usuario.nombre = data["nombre"]
        usuario.apellido = data["apellido"]
        # Solo hashear y guardar la contraseña si se ingresó una nueva
        if data.get("password"):
            hashed_pass = bcrypt.generate_password_hash(data["password"]).decode('utf-8')
            usuario.password = hashed_pass
        usuario.activo = (data.get("activo") == "SI")
        usuario.rol_id = int(data["role_id"])

        db.session.commit()
        flash("Usuario actualizado con éxito", "success")
        return redirect(url_for("usuarios.index"))

    data = {
        "email": usuario.email,
        "nombre": usuario.nombre,
        "apellido": usuario.apellido,
        "activo": "SI" if usuario.activo else "NO",
        "role_id": usuario.rol_id,
    }

    return render_template(
        "usuarios/form.html",
        roles=roles,
        data=data,
        usuario=usuario,
        modo="editar"
    )

@usuarios_bp.route("/gestion")
@login_required
def gestion():
    """Muestra la página de gestión de roles y estados de usuarios."""
    usuarios = db.session.query(Usuario).join(Rol).all()

    return render_template("usuarios/gestion.html", usuarios=usuarios)

@usuarios_bp.route("/gestion/rol/<int:id>", methods=["GET", "POST"])
def gestion_rol(id):
    """Permite cambiar el rol de un usuario específico."""
    usuario = db.session.query(Usuario).get(id)
    roles = db.session.query(Rol).all()

    if not usuario:
        flash("Usuario no encontrado", "error")
        return redirect(url_for("usuarios.gestion"))

    if request.method == "POST":
        nuevo_rol_id = int(request.form["rol_id"])
        usuario.rol_id = nuevo_rol_id
        db.session.commit()
        flash("Rol actualizado correctamente", "success")
        return redirect(url_for("usuarios.gestion"))

    return render_template("usuarios/gestion_rol.html", usuario=usuario, roles=roles)


@usuarios_bp.route("/gestion/estado/<int:id>", methods=["GET", "POST"])
def gestion_estado(id):
    """Permite cambiar el estado (activo/inactivo) de un usuario específico."""
    usuario = db.session.query(Usuario).get(id)
    if not usuario:
        flash("Usuario no encontrado", "error")
        return redirect(url_for("usuarios.gestion"))

    if request.method == "POST":
        usuario.activo = not usuario.activo  
        db.session.commit()
        flash("Estado actualizado correctamente", "success")
        return redirect(url_for("usuarios.gestion"))

    return render_template("usuarios/gestion_estado.html", usuario=usuario)



@usuarios_bp.route("/eliminar/<int:id>", methods=["POST"])
def eliminar(id):
    """Elimina un usuario de la base de datos."""
    usuario = db.session.query(Usuario).get(id)

    if not usuario:
        flash("Usuario no encontrado", "danger")
        return redirect(url_for("usuarios.index"))

    try:
        db.session.delete(usuario)
        db.session.commit()
        flash("Usuario eliminado correctamente.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error al eliminar el usuario: {str(e)}", "danger")

    return redirect(url_for("usuarios.index"))


@usuarios_bp.route("/usuarios/<int:id>/bloquear", methods=["POST"])
def toggle_bloqueo(id):
    """Bloquea o desbloquea a un usuario, impidiendo o permitiendo su inicio de sesión."""
    usuario = db.session.query(Usuario).get(id)

    if not usuario:
        flash("Usuario no encontrado.", "danger")
        return redirect(url_for("usuarios.index"))

    if usuario.rol and usuario.rol.nombre == "Administrador":
        flash("No se puede bloquear a un Administrador.", "warning")
        return redirect(url_for("usuarios.index"))

    usuario.bloqueado = not usuario.bloqueado
    db.session.commit()

    if usuario.bloqueado:
        flash("Usuario bloqueado correctamente.", "warning")
    else:
        flash("Usuario desbloqueado correctamente.", "success")

    return redirect(url_for("usuarios.index"))
