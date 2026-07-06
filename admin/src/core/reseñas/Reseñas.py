from src.core.board.reseñas import Reseñas
from src.core.board.enums import ReseñaEstado
from src.core.database import db

from src.core.board.sitios import SitioHistorico
from src.core.models.usuario import Usuario
from datetime import datetime
from math import ceil

def listar_reseñas(filtros: dict = None, page: int = 1, per_page: int = 25):
    """Obtiene reseñas aplicando filtros, orden y paginación.

    filtros: dict con posibles claves: estado, sitio, calificacion_min,
             calificacion_max, fecha_desde, fecha_hasta, usuario, orden, direccion
    page: número de página (1-indexed)
    per_page: número de elementos por página

    Retorna un dict con: {
        'reseñas': list, 'total': int, 'pages': int, 'filtros_activos': int
    }
    """
    filtros = filtros or {}

    estado = filtros.get('estado', '')
    sitio_id = filtros.get('sitio', '')
    calificacion_min = filtros.get('calificacion_min', '')
    calificacion_max = filtros.get('calificacion_max', '')
    fecha_desde = filtros.get('fecha_desde', '')
    fecha_hasta = filtros.get('fecha_hasta', '')
    usuario_email = (filtros.get('usuario') or '').strip()
    orden = filtros.get('orden', 'fecha')
    direccion = filtros.get('direccion', 'desc')

    # Construir query base
    query = db.session.query(Reseñas).join(Usuario, isouter=True).join(SitioHistorico, isouter=True)
    filtros_activos = 0

    # Filtro por estado
    if estado and estado in [e.name for e in ReseñaEstado]:
        query = query.filter(Reseñas.estado == ReseñaEstado[estado])
        filtros_activos += 1

    # Filtro por sitio
    if sitio_id:
        try:
            sitio_id_int = int(sitio_id)
            query = query.filter(Reseñas.sitio_id == sitio_id_int)
            filtros_activos += 1
        except (ValueError, TypeError):
            pass

    # Filtro por calificación
    if calificacion_min:
        try:
            cal_min = int(calificacion_min)
            if 1 <= cal_min <= 5:
                query = query.filter(Reseñas.clasificacion >= cal_min)
                filtros_activos += 1
        except ValueError:
            pass

    if calificacion_max:
        try:
            cal_max = int(calificacion_max)
            if 1 <= cal_max <= 5:
                query = query.filter(Reseñas.clasificacion <= cal_max)
                filtros_activos += 1
        except ValueError:
            pass

    # Filtro por fechas
    if fecha_desde:
        try:
            fecha_desde_dt = datetime.strptime(fecha_desde, '%Y-%m-%d')
            query = query.filter(Reseñas.fecha_creacion >= fecha_desde_dt)
            filtros_activos += 1
        except ValueError:
            pass

    if fecha_hasta:
        try:
            fecha_hasta_dt = datetime.strptime(fecha_hasta, '%Y-%m-%d')
            query = query.filter(Reseñas.fecha_creacion <= fecha_hasta_dt)
            filtros_activos += 1
        except ValueError:
            pass

    # Filtro por usuario (email)
    if usuario_email:
        query = query.filter(Usuario.email.ilike(f'%{usuario_email}%'))
        filtros_activos += 1

    # Aplicar ordenamiento
    if orden == 'clasificacion':
        if direccion == 'desc':
            query = query.order_by(Reseñas.clasificacion.desc(), Reseñas.fecha_creacion.desc())
        else:
            query = query.order_by(Reseñas.clasificacion.asc(), Reseñas.fecha_creacion.desc())
    else:  # orden por fecha (predeterminado)
        if direccion == 'desc':
            query = query.order_by(Reseñas.fecha_creacion.desc())
        else:
            query = query.order_by(Reseñas.fecha_creacion.asc())

    # Paginar
    try:
        page = int(page) if page else 1
    except (ValueError, TypeError):
        page = 1
    if page < 1:
        page = 1

    total = query.count()

    pages = ceil(total / per_page) if per_page and per_page > 0 else 1

    offset = (page - 1) * per_page
    reseñas = query.offset(offset).limit(per_page).all()

    return {
        'reseñas': reseñas,
        'total': total,
        'pages': pages,
        'page': page,
        'per_page': per_page,
        'filtros_activos': filtros_activos
    }

def obtener_reseña(reseña_id: int):
    """Obtiene una reseña por ID"""
    return db.session.query(Reseñas).get(reseña_id)

def obtener_motivo_rechazo(reseña_id: int):
    """Obtiene el motivo de rechazo de una reseña"""
    reseña = db.session.query(Reseñas).get(reseña_id)
    if not reseña:
        return None, "Reseña no encontrada."
    
    if reseña.estado != ReseñaEstado.Rechazada:
        return None, "Esta reseña no ha sido rechazada."
    
    if not reseña.motivo_rechazo:
        return None, "No hay motivo de rechazo registrado."
    
    return reseña, None

def aprobar_reseña(reseña_id: int):
    """Aprueba una reseña pendiente"""
    reseña = db.session.query(Reseñas).get(reseña_id)
    if not reseña:
        return False, "Reseña no encontrada."
    
    if reseña.estado != ReseñaEstado.Pendiente:
        return False, "Solo se pueden aprobar reseñas pendientes."
    
    try:
        reseña.estado = ReseñaEstado.Aprobada
        reseña.motivo_rechazo = None  # Limpiar motivo si existía
        db.session.commit()
        usuario_nombre = f"{reseña.usuario.nombre} {reseña.usuario.apellido}" if reseña.usuario else "Usuario"
        return True, f"Reseña de {usuario_nombre} aprobada exitosamente."
    except Exception as e:
        db.session.rollback()
        return False, f"Error al aprobar la reseña: {str(e)}"

def rechazar_reseña(reseña_id: int, motivo: str = ""):
    """Rechaza una reseña pendiente con un motivo"""
    from src.core.validadores import validarMotivoRechazo
    
    # Validar el motivo de rechazo
    errores_motivo = validarMotivoRechazo(motivo)
    if errores_motivo:
        return False, errores_motivo[0]
    
    reseña = db.session.query(Reseñas).get(reseña_id)
    if not reseña:
        return False, "Reseña no encontrada."
    
    if reseña.estado != ReseñaEstado.Pendiente:
        return False, "Solo se pueden rechazar reseñas pendientes."
    
    try:
        reseña.estado = ReseñaEstado.Rechazada
        reseña.motivo_rechazo = motivo.strip()
        db.session.commit()
        usuario_nombre = f"{reseña.usuario.nombre} {reseña.usuario.apellido}" if reseña.usuario else "Usuario"
        return True, f"Reseña de {usuario_nombre} rechazada."
    except Exception as e:
        db.session.rollback()
        return False, f"Error al rechazar la reseña: {str(e)}"

def eliminar_reseña(reseña_id: int):
    """Elimina una reseña"""
    reseña = db.session.query(Reseñas).get(reseña_id)
    if not reseña:
        return False, "Reseña no encontrada."
    
    try:
        usuario_nombre = f"{reseña.usuario.nombre} {reseña.usuario.apellido}" if reseña.usuario else "Usuario"
        db.session.delete(reseña)
        db.session.commit()
        return True, f"Reseña de {usuario_nombre} eliminada exitosamente."
    except Exception as e:
        db.session.rollback()
        return False, f"Error al eliminar la reseña: {str(e)}"