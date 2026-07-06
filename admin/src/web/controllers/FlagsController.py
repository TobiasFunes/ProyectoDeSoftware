from flask import Blueprint, url_for, render_template, redirect, request, flash
from src.core.flags.AdminFlags import listar_flags, toggle_flag
from src.web.handlers.auth import check, login_required

bp_flags = Blueprint("flags", __name__, url_prefix="/flags")

@bp_flags.route("/")
@login_required
@check('flags_edit')
def index():
    """Muestra la lista de todas las flags administrativas del sistema."""
    try:
        flags = listar_flags()
        return render_template('flags/adminFlags.html', flags=flags)
    except Exception as e:
        flash(f"Error al cargar las flags: {str(e)}", "error")
        return render_template('flags/adminFlags.html', flags=[])

@bp_flags.route("/toggle/<nombre>", methods=["POST"])
@login_required
@check('flags_edit')
def toggle(nombre):
    """Cambia el estado de una flag específica (ON/OFF)."""
    try:
        # Obtener parámetros del formulario
        mensaje_mantenimiento = request.form.get('mensaje_mantenimiento', '')
        confirmar = request.form.get('confirmar') == 'on'
        usuario = 'admin'  # Por ahora hardcodeado, más tarde usar autenticación
        
        resultado = toggle_flag(nombre, usuario, mensaje_mantenimiento, confirmar)
        
        if resultado['success']:
            flash(resultado['message'], 'success')
        else:
            flash(resultado['message'], 'error')
            
    except Exception as e:
        flash(f"Error al cambiar el estado de la flag: {str(e)}", "error")
    
    return redirect(url_for("flags.index"))
