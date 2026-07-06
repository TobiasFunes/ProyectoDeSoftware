from flask import Blueprint, render_template, flash, request, redirect, url_for
from src.web.handlers.auth import check, login_required
from src.core.reseñas.Reseñas import (
    listar_reseñas, 
    obtener_reseña, 
    obtener_motivo_rechazo,
    aprobar_reseña, 
    rechazar_reseña, 
    eliminar_reseña
)
from src.core.board.reseñas import Reseñas
from src.core.board.sitios import SitioHistorico
from src.core.board.enums import ReseñaEstado
from src.core.models.usuario import Usuario
from src.core.database import db
from sqlalchemy import and_, or_
from datetime import datetime

bp_reseñas = Blueprint("reseñas", __name__, url_prefix="/resenas")

@bp_reseñas.route("/")
@login_required
@check('reseñas_index')
def index():
    """Muestra la lista de todas las reseñas para su gestión con filtros."""
    try:
        # Recolectar parámetros de filtros y paginación
        filtros = {
            'estado': request.args.get('estado', ''),
            'sitio': request.args.get('sitio', ''),
            'calificacion_min': request.args.get('calificacion_min', ''),
            'calificacion_max': request.args.get('calificacion_max', ''),
            'fecha_desde': request.args.get('fecha_desde', ''),
            'fecha_hasta': request.args.get('fecha_hasta', ''),
            'usuario': request.args.get('usuario', '').strip(),
        }

        # Validar y asignar parámetros de ordenamiento
        orden_por = request.args.get('orden', 'fecha')
        if orden_por not in ['fecha', 'calificacion']:
            orden_por = 'fecha'
        
        direccion = request.args.get('direccion', 'desc')
        if direccion not in ['asc', 'desc']:
            direccion = 'desc'

        filtros.update({'orden': orden_por, 'direccion': direccion})
        # Página actual
        try:
            page = int(request.args.get('page', 1))
        except (ValueError, TypeError):
            page = 1

        # Delegar la obtención de reseñas al core
        resultado = listar_reseñas(filtros=filtros, page=page, per_page=25)
        reseñas = resultado.get('reseñas', [])
        total_resultados = resultado.get('total', 0)
        pages = resultado.get('pages', 1)
        current_page = resultado.get('page', 1)
        per_page = resultado.get('per_page', 25)
        filtros_activos = resultado.get('filtros_activos', 0)
        
        # Obtener datos para los selectores
        sitios = db.session.query(SitioHistorico).filter(SitioHistorico.visible == True).order_by(SitioHistorico.nombre_sitio).all()
        estados = list(ReseñaEstado)

        # Construir dict de args sin 'page' para links de paginación
        args_sin_page = {k: v for k, v in request.args.items() if k != 'page'}
        
        # Calcular índices para mostrar "Mostrando X-Y de Z"
        if total_resultados > 0:
            start_idx = (current_page - 1) * per_page + 1
            end_idx = min(current_page * per_page, total_resultados)
        else:
            start_idx = end_idx = 0

        return render_template('reseñas/listado.html', 
                             reseñas=reseñas,
                             sitios=sitios,
                             estados=estados,
                             filtros_activos=filtros_activos,
                             total_resultados=total_resultados,
                             start_idx=start_idx,
                             end_idx=end_idx,
                             pagination={'pages': pages, 'page': current_page, 'per_page': per_page, 'has_prev': current_page > 1, 'has_next': current_page < pages, 'prev_num': current_page - 1, 'next_num': current_page + 1},
                             args_filtros=request.args,
                             args_sin_page=args_sin_page)
                             
    except Exception as e:
        flash(f"Error al cargar las reseñas: {str(e)}", "error")
        return render_template('reseñas/listado.html', reseñas=[], sitios=[], estados=[])

@bp_reseñas.route("/<int:resena_id>")
@login_required
@check('reseñas_index')
def detalle(resena_id):
    """Muestra el detalle completo de una reseña con todas las acciones"""
    reseña = obtener_reseña(resena_id)
    
    if not reseña:
        flash("Reseña no encontrada.", "error")
        return redirect(url_for('reseñas.index'))
    
    return render_template('reseñas/detalle.html', reseña=reseña)

@bp_reseñas.route("/<int:resena_id>/aprobar", methods=["POST"])
@login_required
@check('reseñas_update')
def aprobar(resena_id):
    """Aprueba una reseña específica."""
    exito, mensaje = aprobar_reseña(resena_id)
    
    if exito:
        flash(mensaje, "success")
    else:
        flash(mensaje, "error" if "no encontrada" in mensaje.lower() else "warning")
    
    return redirect(url_for('reseñas.detalle', resena_id=resena_id))

@bp_reseñas.route("/<int:resena_id>/motivo", methods=["GET"])
@login_required
@check('reseñas_index')
def ver_motivo(resena_id):
    """Muestra el motivo de rechazo de una reseña"""
    reseña, error = obtener_motivo_rechazo(resena_id)
    
    if error:
        flash(error, "error")
        return redirect(url_for('reseñas.index'))
    
    return render_template('reseñas/ver_motivo.html', reseña=reseña)

@bp_reseñas.route("/<int:resena_id>/rechazar", methods=["POST"])
@login_required
@check('reseñas_update')
def rechazar(resena_id):
    """Rechaza una reseña específica, guardando un motivo."""
    motivo = request.form.get('motivo', '').strip()
    exito, mensaje = rechazar_reseña(resena_id, motivo)
    
    if exito:
        flash(mensaje, "success")
    else:
        flash(mensaje, "error" if "no encontrada" in mensaje.lower() else "warning")
    
    return redirect(url_for('reseñas.detalle', resena_id=resena_id))

@bp_reseñas.route("/<int:resena_id>/eliminar", methods=["POST"])
@login_required
@check('reseñas_delete')
def eliminar(resena_id):
    """Elimina una reseña de forma permanente."""
    exito, mensaje = eliminar_reseña(resena_id)
    
    if exito:
        flash(mensaje, "success")
    else:
        flash(mensaje, "error")
    
    return redirect(url_for('reseñas.index'))
