from flask import Blueprint, url_for, render_template, redirect, request, flash
from src.core.tags.Tags import (
    listar_tags, 
    obtener_tag_por_id, 
    crear_tag, 
    actualizar_tag, 
    eliminar_tag,
    obtener_sitios_por_tag
)
from src.web.handlers.auth import check, login_required

bp_tags = Blueprint("tags", __name__, url_prefix="/tags")

@bp_tags.get('/')
@login_required
@check('tag_index')
def index():
    """Renderiza la página principal de gestión de tags."""
    return render_template('tags/index.html')

@bp_tags.route("/listar")
@login_required
@check('tag_index')
def listar():
    """Muestra una lista paginada y ordenable de todos los tags."""
    try:
        page = request.args.get('page', 1, type=int)
        orden_por = request.args.get('orden_por', 'nombre')
        direccion = request.args.get('direccion', 'asc')
        
        # Validar parámetros de ordenamiento
        if orden_por not in ['nombre', 'fecha_creacion']:
            orden_por = 'nombre'
        if direccion not in ['asc', 'desc']:
            direccion = 'asc'
        
        pagination = listar_tags(page=page, per_page=25, orden_por=orden_por, direccion=direccion)
        
        return render_template('tags/listado.html', 
                             pagination=pagination, 
                             orden_por=orden_por, 
                             direccion=direccion)
    except Exception as e:
        flash(f"Error al cargar las tags: {str(e)}", "error")
        # Crear paginación vacía para evitar errores en template
        from collections import namedtuple
        EmptyPagination = namedtuple('Pagination', ['items', 'page', 'pages', 'total', 'has_prev', 'has_next', 'prev_num', 'next_num'])
        empty_pagination = EmptyPagination([], 1, 0, 0, False, False, None, None)
        return render_template('tags/listado.html', 
                             pagination=empty_pagination, 
                             orden_por='nombre', 
                             direccion='asc')

@bp_tags.route("/formulario", methods=["GET", "POST"])
@login_required
@check('tag_create')
def formulario():
    """Maneja la creación de un nuevo tag (GET para el formulario, POST para el envío)."""
    if request.method == "POST":
        try:
            nombre = request.form.get("nombre", "").strip()
            
            # Crear tag en base de datos con validaciones (slug se genera automáticamente)
            nueva_tag, error = crear_tag(nombre)
            
            if error:
                flash(error, "error")
                return render_template('tags/crear.html', nombre=nombre)
            
            flash(f"Tag '{nueva_tag.nombre}' creado exitosamente", "success")
            return redirect(url_for('tags.listar'))
            
        except Exception as e:
            flash(f"Error inesperado al crear la tag: {str(e)}", "error")
            return render_template('tags/crear.html', nombre=request.form.get("nombre", ""))
    
    # Si es GET, mostrar formulario de creación
    return render_template('tags/crear.html')

@bp_tags.route("/formulario/<int:id>", methods=["GET", "POST"])
@login_required
@check('tag_update')
def editar(id):
    """Maneja la edición de un tag existente (GET para el formulario, POST para la actualización)."""
    if request.method == "POST":
        try:
            nombre = request.form.get("nombre", "").strip()
            
            # Actualizar tag en base de datos con validaciones (slug se genera automáticamente)
            tag_actualizado, error = actualizar_tag(id, nombre)
            
            if error:
                flash(error, "error")
                # Recargar el tag original para el formulario
                tag = obtener_tag_por_id(id)
                if not tag:
                    return redirect(url_for('tags.listar'))
                return render_template('tags/editar.html', tag=tag, nombre=nombre)
            
            flash(f"Tag '{tag_actualizado.nombre}' actualizado exitosamente", "success")
            return redirect(url_for('tags.listar'))
            
        except Exception as e:
            flash(f"Error inesperado al actualizar la tag: {str(e)}", "error")
            tag = obtener_tag_por_id(id)
            return render_template('tags/editar.html', tag=tag)
    
    # Si es GET, buscar el tag y mostrar formulario de edición
    try:
        tag = obtener_tag_por_id(id)
        if not tag:
            flash("Tag no encontrado", "error")
            return redirect(url_for('tags.listar'))
        
        return render_template('tags/editar.html', tag=tag)
    except Exception as e:
        flash(f"Error al cargar la tag: {str(e)}", "error")
        return redirect(url_for('tags.listar'))

@bp_tags.route("/eliminar/<int:id>", methods=["POST"])
@login_required
@check('tag_delete')
def eliminar(id):
    """Elimina un tag de la base de datos."""
    try:
        exito, error = eliminar_tag(id)
        if exito:
            flash("Tag eliminado exitosamente", "success")
        else:
            flash(error or "No se pudo eliminar el tag", "error")
    except Exception as e:
        flash(f"Error inesperado al eliminar la tag: {str(e)}", "error")
    
    return redirect(url_for('tags.listar'))

@bp_tags.route("/ver_sitios/<int:id>", methods=["GET"])
@login_required
@check('tag_index')
def ver_sitios(id):
    """Ruta para ver sitios asociados a un tag"""
    try:
        tag, sitios = obtener_sitios_por_tag(id)
        if tag is None:
            flash("Tag no encontrado", "error")
            return redirect(url_for('tags.listar'))
        
        return render_template('tags/ver_sitios.html', tag=tag, sitios=sitios)
    except Exception as e:
        flash(f"Error al cargar los sitios: {str(e)}", "error")
        return redirect(url_for('tags.listar'))
