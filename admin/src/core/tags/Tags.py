from src.core.board.tags import Tags
from src.core.database import db
from sqlalchemy import func
from src.core.validadores import validarTag, generar_slug_desde_nombre

def listar_tags(page=1, per_page=25, orden_por='nombre', direccion='asc'):
    """Lista las tags con paginación y ordenamiento"""
    try:
        # Contar total de registros
        total = db.session.query(Tags).count()
        
        # Calcular offset
        offset = (page - 1) * per_page
        
        # Configurar ordenamiento
        query = db.session.query(Tags)
        
        if orden_por == 'fecha_creacion':
            if direccion == 'desc':
                query = query.order_by(Tags.fecha_creacion.desc())
            else:
                query = query.order_by(Tags.fecha_creacion.asc())
        else:  # ordenar por nombre por defecto
            if direccion == 'desc':
                query = query.order_by(Tags.nombre.desc())
            else:
                query = query.order_by(Tags.nombre.asc())
        
        # Obtener los tags paginados
        tags = query.offset(offset).limit(per_page).all()
        
        # Crear objeto de paginación manual
        has_prev = page > 1
        has_next = offset + per_page < total
        prev_num = page - 1 if has_prev else None
        next_num = page + 1 if has_next else None
        pages = (total + per_page - 1) // per_page  # Cálculo de páginas totales
        
        # Crear un objeto simple que simule la paginación
        class SimplePagination:
            def __init__(self, items, page, pages, total, has_prev, has_next, prev_num, next_num):
                self.items = items
                self.page = page
                self.pages = pages
                self.total = total
                self.has_prev = has_prev
                self.has_next = has_next
                self.prev_num = prev_num
                self.next_num = next_num
        
        return SimplePagination(tags, page, pages, total, has_prev, has_next, prev_num, next_num)
        
    except Exception as e:
        db.session.rollback()
        raise e

def contar_tags():
    """Cuenta el total de tags"""
    return db.session.query(Tags).count()

def obtener_tag_por_id(id: int):
    """Obtiene una tag específica por su ID"""
    try:
        return db.session.query(Tags).filter_by(id=id).first()
    except Exception as e:
        db.session.rollback()
        raise e

def obtener_tag_por_nombre(nombre: str):
    """Obtiene una tag específica por su nombre"""
    try:
        return db.session.query(Tags).filter_by(nombre=nombre).first()
    except Exception as e:
        db.session.rollback()
        raise e

def obtener_tag_por_nombre_case_insensitive(nombre: str):
    """Obtiene una tag por nombre ignorando mayúsculas/minúsculas"""
    try:
        return db.session.query(Tags).filter(func.lower(Tags.nombre) == func.lower(nombre)).first()
    except Exception as e:
        db.session.rollback()
        raise e

def obtener_tag_por_slug(slug: str):
    """Obtiene una tag específica por su slug"""
    try:
        return db.session.query(Tags).filter_by(slug=slug).first()
    except Exception as e:
        db.session.rollback()
        raise e

def crear_tag(nombre: str, slug: str = None):
    """Crea una nueva tag con validaciones. El slug se genera automáticamente desde el nombre."""
    try:
        # Preparar datos para validación
        data = {"nombre": nombre.strip() if nombre else "", "slug": ""}
        
        # Validar datos
        errores = validarTag(data)
        if errores:
            raise ValueError(f"Errores de validación: {errores}")
        
        # Generar slug automáticamente desde el nombre
        slug_final = generar_slug_desde_nombre(data["nombre"])
        
        from datetime import datetime, timezone
        nueva_tag = Tags(
            nombre=data["nombre"], 
            slug=slug_final,
            fecha_creacion=datetime.now(timezone.utc)
        )
        db.session.add(nueva_tag)
        db.session.commit()
        return nueva_tag, None  # (tag, errores)
    except ValueError as ve:
        db.session.rollback()
        return None, str(ve)
    except Exception as e:
        db.session.rollback()
        raise e

def actualizar_tag(id: int, nombre: str, slug: str = None):
    """Actualiza una tag existente con validaciones. El slug se genera automáticamente desde el nombre."""
    try:
        tag = db.session.query(Tags).filter_by(id=id).first()
        if not tag:
            return None, "Tag no encontrado"
        
        # Preparar datos para validación
        data = {"nombre": nombre.strip() if nombre else "", "slug": ""}
        
        # Validar datos (pasando el tag existente para permitir mantener el mismo nombre)
        errores = validarTag(data, tag)
        if errores:
            return None, f"Errores de validación: {errores}"
        
        # Generar slug automáticamente desde el nombre
        slug_final = generar_slug_desde_nombre(data["nombre"])
        
        tag.nombre = data["nombre"]
        tag.slug = slug_final
        db.session.commit()
        return tag, None  # (tag, error)
    except Exception as e:
        db.session.rollback()
        raise e

def eliminar_tag(id: int):
    """Elimina una tag por su ID con verificación de uso"""
    try:
        tag = db.session.query(Tags).filter_by(id=id).first()
        if not tag:
            return False, "Tag no encontrado"
        
        # Verificar si el tag está asignado a algún sitio
        # Nota: Esta verificación depende de cómo esté implementada la relación
        # Por ahora, asumo que hay una tabla de relación o campo en SitioHistorico
        if verificar_tag_en_uso(id):
            return False, f"No se puede eliminar el tag '{tag.nombre}' porque está asignado a uno o más sitios"
        
        db.session.delete(tag)
        db.session.commit()
        return True, None  # (success, error)
    except Exception as e:
        db.session.rollback()
        raise e

def verificar_tag_en_uso(tag_id: int):
    """Verifica si un tag está siendo usado por algún sitio"""
    try:
        tag = db.session.query(Tags).filter_by(id=tag_id).first()
        if not tag:
            return False
        
        # Verificar si el tag tiene sitios asociados
        return len(tag.sitios) > 0
        
    except Exception as e:
        db.session.rollback()
        return True  # En caso de error, mejor prevenir la eliminación

def obtener_sitios_por_tag(tag_id: int):
    """Obtiene los sitios asociados a un tag"""
    try:
        tag = db.session.query(Tags).filter_by(id=tag_id).first()
        if not tag:
            return None, "Tag no encontrado"
        
        # Obtener los sitios asociados a través de la relación many-to-many
        sitios = tag.sitios
        
        return tag, sitios
        
    except Exception as e:
        db.session.rollback()
        raise e

