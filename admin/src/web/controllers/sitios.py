from flask import Blueprint, current_app, flash, render_template, request, redirect, url_for, session, jsonify
from datetime import datetime, timezone
from src.core.board.imagenSitios import Imagen
from src.core.database import db
from src.core import board, auth
from src.core.board.enums import EstadoConservacionEnum, CategoriaSitioEnum
from src.core.validadores import validarSitio
from src.web.handlers.auth import check, login_required
from src.web.helpers import process_images_for_minio, get_sorted_tags

bp = Blueprint('sitios', __name__, url_prefix='/sitios')
PER_PAGE = 25
FILTER_KEYS = ('ciudad', 'provincia', 'estado', 'fecha_desde', 'fecha_hasta', 'visible', 'texto')


def _pagination_bounds(pagination):
    """Calcula el rango de ítems que se muestran en la página actual."""
    if pagination.total == 0:
        return 0, 0
    start = (pagination.page - 1) * pagination.per_page + 1
    end = min(pagination.page * pagination.per_page, pagination.total)
    return start, end


def _query_args_without_page():
    """Devuelve los argumentos de la URL actual sin el parámetro 'page'."""
    return {key: value for key, value in request.args.items() if key != 'page'}

@bp.get('/')
@login_required
@check('sitio_index')
def index():
    """Renderiza la página principal de gestión de sitios."""
    return render_template('sitios/index.html')

@bp.get('/listar')
@login_required
@check('sitio_index')
def listar():
    """Muestra una lista paginada y filtrable de todos los sitios."""
    page = request.args.get('page', type=int, default=1)
    filtros = {
        'ciudad': request.args.get('ciudad'),
        'provincia': request.args.get('provincia'),
        'estado': request.args.get('estado'),
        'fecha_desde': request.args.get('fecha_desde'),
        'fecha_hasta': request.args.get('fecha_hasta'),
        'visible': request.args.get('visible'),
        'texto': request.args.get('texto'),
        'tags': [int(tid) for tid in request.args.getlist('tags') if tid.isdigit()],
        'orden': request.args.get('orden', 'fecha'),
        'direccion': request.args.get('direccion', 'desc'),
        'page': page,
        'per_page': PER_PAGE
    }
    pag = board.list_sitios(filtros)
    if page > 1 and pag.total > 0 and page > pag.pages:
        args = _query_args_without_page()
        args['page'] = pag.pages
        return redirect(url_for('sitios.listar', **args))

    start_idx, end_idx = _pagination_bounds(pag)
    activos = [key for key in FILTER_KEYS if filtros.get(key)]
    args_sin_page = _query_args_without_page()
    all_tags = sorted(board.get_all_tags(), key=lambda t: t.nombre.lower())
    return render_template('sitios/listar.html',
                           sitios=pag.items,
                           total_resultados=pag.total,
                           pagination=pag,
                           args_sin_page=args_sin_page,
                           start_idx=start_idx,
                           end_idx=end_idx,
                           filtros_activos=len(activos),
                           tags=all_tags)

@bp.get('/alta')
@login_required
@check('sitio_create')
def crear_form():
    """Muestra el formulario para crear un nuevo sitio."""
    estados = list(EstadoConservacionEnum)
    categorias = list(CategoriaSitioEnum)
    tags = get_sorted_tags()
    return render_template('sitios/crear.html', estados=estados, categorias=categorias, tags=tags)

@bp.post('/crear')
@login_required
@check('sitio_create')
def create_sitio():
    """Procesa el formulario de creación de un nuevo sitio y lo guarda en la base de datos."""
    data, errors = validarSitio(request.form)
    if errors:
        for e in errors:
            flash(e, 'danger')
        tags = get_sorted_tags()
        return render_template('sitios/crear.html',
                               estados=list(EstadoConservacionEnum),
                               categorias=list(CategoriaSitioEnum),
                               tags=tags,
                               form=request.form)
    
    user_email = session.get("user")
    current_user = auth.find_user(user_email)
    if not current_user:
        flash("Error de autenticación. Por favor, inicie sesión de nuevo.", "danger")
        return redirect(url_for("auth.login"))
    
    tags_ids = request.form.getlist('tags_ids')
    tags_ids = [int(tid) for tid in tags_ids if tid.isdigit()]

    sitio = board.create_sitio(
        id_user=current_user.id,
        nombre_sitio=data['nombre'],
        descripcion_breve=data['descripcion_breve'],
        descripcion_completa=data['descripcion_completa'],
        ciudad=data['ciudad'],
        provincia=data['provincia'],
        lat=data['lat'],
        lng=data['lng'],
        estado_conservacion=data['estado_enum'],
        categoria=data['categoria_enum'],
        anio_inauguracion=data['anio_inauguracion'],
        fecha_de_registro=datetime.now(timezone.utc),
        visible='visible' in request.form,
        tags_ids=tags_ids,
        imagenes=None
    )
    
    if not sitio:
        flash("Ya existe un sitio con ese nombre. Por favor, use un nombre diferente.", "danger")
        tags = get_sorted_tags()
        return render_template('sitios/crear.html',
                               estados=list(EstadoConservacionEnum),
                               categorias=list(CategoriaSitioEnum),
                               tags=tags,
                               form=request.form)

    return redirect(url_for('sitios.listar'))

@bp.get('/<int:sitio_id>/editar')
@login_required
@check('sitio_update')
def editar_form(sitio_id):
    """Muestra el formulario para editar un sitio existente."""
    sitio = board.get_sitio(sitio_id) 
    if not sitio:
        flash("Sitio no encontrado", "danger")
        return redirect(url_for('sitios.listar'))

    estados = list(EstadoConservacionEnum)
    categorias = list(CategoriaSitioEnum)
    tags = get_sorted_tags()
    selected_tag_ids = {tag.id for tag in sitio.tags}
    return render_template('sitios/editar.html',
                           sitio=sitio,
                           estados=estados,
                           categorias=categorias,
                           tags=tags,
                           selected_tag_ids=selected_tag_ids)

@bp.post('/<int:sitio_id>/editar')
@login_required
@check('sitio_update')
def editar(sitio_id):
    """Procesa el formulario de edición de un sitio y actualiza la base de datos."""
    sitio = board.get_sitio(sitio_id)
    if not sitio:
        flash("Sitio no encontrado", "danger")
        return redirect(url_for('sitios.listar'))

    data, errors = validarSitio(request.form)
    if errors:
        for e in errors:
            flash(e, 'danger')
        tags = get_sorted_tags()
        selected_tag_ids = {int(tid) for tid in request.form.getlist('tags_ids') if tid.isdigit()}
        return render_template('sitios/editar.html',
                               sitio=sitio,
                               estados=list(EstadoConservacionEnum),
                               categorias=list(CategoriaSitioEnum),
                               tags=tags,
                               selected_tag_ids=selected_tag_ids,
                               form=request.form)

    user_email = session.get("user")
    current_user = auth.find_user(user_email)
    if not current_user:
        flash("Error de autenticación. Por favor, inicie sesión de nuevo.", "danger")
        return redirect(url_for("auth.login"))
    
    tags_ids = request.form.getlist('tags_ids')
    tags_ids = [int(tid) for tid in tags_ids if tid.isdigit()]
    
    imagenes = []
    if 'imagenes' in request.files:
        files = request.files.getlist('imagenes')
        saved_count = len(sitio.imagenes) if sitio.imagenes else 0
        imagenes, img_errors = process_images_for_minio(files, sitio_id, existing_count=saved_count)
        for err in img_errors:
            flash(err, 'danger')
    
    visible = 'visible' in request.form
    
    result = board.update_sitio(
        sitio_id=sitio_id,
        id_user=current_user.id,
        nombre_sitio=data['nombre'],
        descripcion_breve=data['descripcion_breve'],
        descripcion_completa=data['descripcion_completa'],
        ciudad=data['ciudad'],
        provincia=data['provincia'],
        lat=data['lat'],
        lng=data['lng'],
        estado_conservacion=data['estado_enum'],
        categoria=data['categoria_enum'],
        anio_inauguracion=data['anio_inauguracion'],
        visible=visible,
        tags_ids=tags_ids,
        imagenes=imagenes if imagenes else None
    )
    
    if not result:
        flash("Ya existe otro sitio con ese nombre. Por favor, use un nombre diferente.", "danger")
        tags = get_sorted_tags()
        selected_tag_ids = {int(tid) for tid in request.form.getlist('tags_ids') if tid.isdigit()}
        return render_template('sitios/editar.html',
                               sitio=sitio,
                               estados=list(EstadoConservacionEnum),
                               categorias=list(CategoriaSitioEnum),
                               tags=tags,
                               selected_tag_ids=selected_tag_ids,
                               form=request.form)

    flash("Sitio actualizado correctamente.", "success")
    return redirect(url_for('sitios.listar'))


@bp.post('/<int:sitio_id>/eliminar')
@login_required
@check('sitio_delete')
def eliminar(sitio_id):
    """Elimina un sitio de la base de datos."""
    sitio = board.get_sitio(sitio_id)
    if not sitio:
        flash("Sitio no encontrado", "danger")
        return redirect(url_for('sitios.listar'))

    user_email = session.get("user")
    current_user = auth.find_user(user_email)
    if not current_user:
        flash("Error de autenticación. Por favor, inicie sesión de nuevo.", "danger")
        return redirect(url_for("auth.login"))

    if board.delete_sitio(sitio_id, current_user.id):
        flash("Sitio eliminado correctamente", "danger")
    else:
        flash("No se pudo eliminar el sitio. Verifique los logs para más detalles.", "danger")
    return redirect(url_for('sitios.listar'))

@bp.post('/<int:sitio_id>/imagen/eliminar/<int:imagen_id>')
@login_required
@check('sitio_update')
def eliminar_imagen(sitio_id, imagen_id):
    """Elimina una imagen asociada a un sitio, tanto de la DB como de MinIO."""
    try:
        sitio = board.get_sitio(sitio_id)
        if not sitio:
            return jsonify({'status': 'error', 'message': 'Sitio no encontrado'}), 404
        
        imagen = board.get_imagen(imagen_id)
        if not imagen or imagen.sitio_id != sitio_id:
            return jsonify({'status': 'error', 'message': 'Imagen no encontrada'}), 404
        
        if imagen.es_portada:
            return jsonify({'status': 'error', 'message': 'No se puede eliminar la imagen portada del sitio'}), 403
        
        if imagen.url:
            try:
                from minio.error import S3Error
                client = current_app.storage
                bucket = current_app.config.get("MINIO_BUCKET", "grupo30")
                
                if imagen.url.startswith(("minio://", "s3://")):
                    url_parts = imagen.url.split("/", 3)
                    object_name = url_parts[3] if len(url_parts) >= 4 else f"sitios/{sitio_id}/{imagen.nombre_archivo}"
                else:
                    object_name = f"sitios/{sitio_id}/{imagen.nombre_archivo}"
                
                client.remove_object(bucket, object_name)
            except S3Error as e:
                pass
            except Exception as e:
                print(f"Aviso: No se pudo eliminar de MinIO: {e}")
        
        
        if not board.delete_imagen(imagen_id):
            return jsonify({'status': 'error', 'message': 'Error al eliminar'}), 500
        
        return jsonify({'status': 'ok'}), 200
    
    except Exception as e:
        print(f"Error en eliminar_imagen: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@bp.post('/<int:sitio_id>/imagen/portada/<int:imagen_id>')
@login_required
@check('sitio_update')
def toggle_portada(sitio_id, imagen_id):
    """Establece o quita una imagen como portada de un sitio."""
    try:
        sitio = board.get_sitio(sitio_id)
        if not sitio:
            return jsonify({'status': 'error', 'message': 'Sitio no encontrado'}), 404
        
        imagen = board.get_imagen(imagen_id)
        if not imagen or imagen.sitio_id != sitio_id:
            return jsonify({'status': 'error', 'message': 'Imagen no encontrada'}), 404
        
        if imagen.es_portada:
            board.unset_portada(imagen_id)
            es_portada = False
        else:
            board.set_portada(imagen_id)
            es_portada = True
        
        return jsonify({'status': 'ok', 'es_portada': es_portada}), 200
    
    except Exception as e:
        print(f"Error en toggle_portada: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@bp.post('/<int:sitio_id>/imagenes/reordenar')
@login_required
@check('sitio_update')
def reordenar_imagenes(sitio_id):
    """
    Recibe una lista de IDs de imágenes y actualiza su orden en la base de datos.
    Espera un JSON: { "orden_ids": [1, 5, 20, 3] }
    """
    sitio = board.get_sitio(sitio_id)
    if not sitio:
        return jsonify({'status': 'error', 'message': 'Sitio no encontrado'}), 404
    
    data = request.get_json()
    if not data or 'orden_ids' not in data:
        return jsonify({'status': 'error', 'message': 'Datos inválidos, se requiere orden_ids'}), 400
    
    orden_ids = data['orden_ids']
    
    
    if not isinstance(orden_ids, list):
        return jsonify({'status': 'error', 'message': 'El formato de orden_ids debe ser una lista'}), 400

    
    success = board.update_imagenes_orden(sitio_id, orden_ids)

    if success:
        
        try:
            imágenes = db.session.query(Imagen).filter(Imagen.sitio_id == sitio_id).order_by(Imagen.orden.asc()).all()
            imagenes_data = [{'id': im.id, 'orden': im.orden} for im in imágenes]
            return jsonify({'status': 'ok', 'message': 'Orden actualizado correctamente', 'imagenes': imagenes_data}), 200
        except Exception as e:
            print(f"Error al devolver imágenes ordenadas: {e}")
            return jsonify({'status': 'ok', 'message': 'Orden actualizado correctamente'}), 200
    else:
        return jsonify({'status': 'error', 'message': 'Hubo un error interno al guardar el orden'}), 500

@bp.get('/tags/<int:id_sitio>')
@login_required
@check('sitio_index')
def ver_tags(id_sitio):
    """Ruta para ver los tags asociados a un sitio"""
    try:
        sitio = board.get_sitio(id_sitio)
        if not sitio:
            flash("Sitio no encontrado", "error")
            return redirect(url_for('sitios.listar'))
        
        # Los tags están en la relación sitio.tags
        tags = sitio.tags
        
        return render_template('sitios/ver_tags.html', sitio=sitio, tags=tags)
    except Exception as e:
        flash(f"Error al cargar los tags: {str(e)}", "error")
        return redirect(url_for('sitios.listar'))