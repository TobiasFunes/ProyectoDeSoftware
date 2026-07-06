from flask import Blueprint, render_template, request, redirect, url_for
from src.core import board
from src.web.handlers.auth import check, login_required

bp_historial = Blueprint('historial', __name__, url_prefix='/historial')
PER_PAGE = 25

@bp_historial.route('/<int:id_sitio>')
@login_required
@check('historial_view')
def listar_sitio(id_sitio):
    """Muestra el historial de modificaciones para un sitio específico."""
    sitio = board.get_sitio(id_sitio)
    if not sitio:
        return render_template('historial/listar.html', paginacion=None, sitio_filtrado=None, titulo="Sitio no encontrado"), 404

    page = request.args.get('page', 1, type=int)
    filtros = {
        'usuario': request.args.get('usuario'),
        'accion': request.args.get('accion'),
        'fecha_desde': request.args.get('fecha_desde'),
        'fecha_hasta': request.args.get('fecha_hasta'),
        'page': page,
        'per_page': PER_PAGE
    }

    paginacion = board.list_historial(filtros, sitio_id=id_sitio)
    return render_template('historial/listar.html', paginacion=paginacion, sitio_filtrado=sitio, titulo=f"Historial de {sitio.nombre_sitio}")