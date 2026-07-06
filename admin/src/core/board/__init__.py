from geoalchemy2 import WKTElement, functions as geofunctions, Geography
from sqlalchemy import or_, and_
from src.core.database import db
from src.core.board.tags import Tags
from .sitios import SitioHistorico, EstadoConservacionEnum, CategoriaSitioEnum
from sqlalchemy import select, func
from datetime import datetime, timezone
from .historial import HistorialModificaciones
from src.core.models.usuario import Usuario
from src.core.board.imagenSitios import Imagen
from .reseñas import Reseñas
from .enums import ReseñaEstado
import traceback
from sqlalchemy.orm import joinedload

__all__ = [
    "SitioHistorico",
    "EstadoConservacionEnum",
    "CategoriaSitioEnum",
    "HistorialModificaciones",
    "Usuario",
    "Imagen",
    "Reseñas",
    "ReseñaEstado",
    "list_sitios_portal",
    "get_all_tags",
    "get_resenas_by_sitio",
    "get_resenas_by_usuario",
    "is_favorited",
    "add_to_favorites",
    "remove_from_favorites",
    "get_resena_by_id",
    "get_usuario_by_email",
]

class Pagination:
    """Clase auxiliar para gestionar la paginación de resultados de una consulta."""
    
    def __init__(self, items, total, page, per_page):
        """Inicializa el objeto de paginación."""
        self.items = items
        self.total = total
        self.page = page
        self.per_page = per_page
        self.pages = max(1, (total + per_page - 1) // per_page)

    @property
    def has_prev(self):
        """Indica si hay una página anterior."""
        return self.page > 1

    @property
    def has_next(self):
        """Indica si hay una página siguiente."""
        return self.page < self.pages

    @property
    def prev_num(self):
        """Devuelve el número de la página anterior."""
        return self.page - 1 if self.has_prev else None

    @property
    def next_num(self):
        """Devuelve el número de la página siguiente."""
        return self.page + 1 if self.has_next else None


def list_sitios(filtros, paginate=True):
    """Obtiene una lista de sitios históricos aplicando filtros, ordenamiento y paginación."""
    query = db.session.query(SitioHistorico)

    ciudad = filtros.get("ciudad")
    if ciudad:
        query = query.filter(SitioHistorico.ciudad.ilike(f"%{ciudad}%"))

    provincia = filtros.get("provincia")
    if provincia:
        query = query.filter(SitioHistorico.provincia == provincia)

    estado_str = filtros.get("estado")
    if estado_str:
        estado_enum = next((e for e in EstadoConservacionEnum if e.value == estado_str), None)
        if estado_enum:
            query = query.filter(SitioHistorico.estado_conservacion == estado_enum)

    texto = filtros.get("texto")
    if texto:
        like = f"%{texto}%"
        query = query.filter(or_(
            SitioHistorico.nombre_sitio.ilike(like),
            SitioHistorico.descripcion_breve.ilike(like),
            SitioHistorico.descripcion_completa.ilike(like)
        ))

    tags = filtros.get("tags")

    if tags:
        condiciones = [SitioHistorico.tags.any(Tags.id == tag_id) for tag_id in tags]
    
        query = query.filter(and_(*condiciones))

    if filtros.get("visible"):
        query = query.filter(SitioHistorico.visible.is_(True))

    def _parse_date(s):
        if not s:
            return None
        try:
            return datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        except ValueError:
            return None

    fecha_desde = _parse_date(filtros.get("fecha_desde"))
    fecha_hasta = _parse_date(filtros.get("fecha_hasta"))
    if fecha_desde and fecha_hasta:
        query = query.filter(and_(SitioHistorico.fecha_de_registro >= fecha_desde,
                                  SitioHistorico.fecha_de_registro <= fecha_hasta))
    elif fecha_desde:
        query = query.filter(SitioHistorico.fecha_de_registro >= fecha_desde)
    elif fecha_hasta:
        query = query.filter(SitioHistorico.fecha_de_registro <= fecha_hasta)

    orden_raw = filtros.get("orden", "fecha")
    alias = {
        "fecha": "fecha_de_registro",
        "nombre": "nombre_sitio",
    }
    orden_campo = alias.get(orden_raw, orden_raw)
    direccion = filtros.get("direccion", "desc")
    if hasattr(SitioHistorico, orden_campo):
        col = getattr(SitioHistorico, orden_campo)
        query = query.order_by(col.asc() if direccion == "asc" else col.desc())
    else:
        query = query.order_by(SitioHistorico.fecha_de_registro.desc())

    if paginate:
        page = filtros.get("page", 1)
        per_page = filtros.get("per_page", 25)
        try:
            page = int(page)
        except (TypeError, ValueError):
            page = 1
        try:
            per_page = int(per_page)
        except (TypeError, ValueError):
            per_page = 25
        if page < 1:
            page = 1
        if per_page < 1:
            per_page = 1
        if per_page > 25:
            per_page = 25

        total = query.order_by(None).count()
        items = query.offset((page - 1) * per_page).limit(per_page).all()
        return Pagination(items, total, page, per_page)
    else:
        items = query.all()
        return items

def _parse_float(value):
    """Convierte un valor a float, manejando comas y valores nulos."""
    if value is None:
        return None
    s = str(value).strip().replace(',', '.')
    if s == '' or s.lower() in ('none', 'no', 'n/a'):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def create_sitio(**Kwargs):
    """Crea un nuevo sitio histórico en la base de datos."""
    nombre_sitio = Kwargs.get('nombre_sitio')
    descripcion_breve = Kwargs.get('descripcion_breve')
    descripcion_completa = Kwargs.get('descripcion_completa')
    ciudad = Kwargs.get('ciudad')
    provincia = Kwargs.get('provincia')

    # Validate unique name (case-insensitive) only if nombre_sitio is not None
    if nombre_sitio:
        sitio_existente = db.session.query(SitioHistorico).filter(
            func.lower(SitioHistorico.nombre_sitio) == func.lower(nombre_sitio)
        ).first()
        
        if sitio_existente:
            print(f"Error: Ya existe un sitio con el nombre '{nombre_sitio}'")
            return None

    lat_raw = Kwargs.get('latitud', Kwargs.get('lat', None))
    lon_raw = Kwargs.get('longitud', Kwargs.get('lng', Kwargs.get('lon', None)))

    lat_f = _parse_float(lat_raw)
    lon_f = _parse_float(lon_raw)

    point = None
    if lat_f is not None and lon_f is not None:
        point = WKTElement(f'POINT({lon_f} {lat_f})', srid=4326)

    estado_conservacion = Kwargs.get('estado_conservacion')
    categoria = Kwargs.get('categoria')
    anio_inauguracion = Kwargs.get('anio_inauguracion')
    fecha_de_registro = Kwargs.get('fecha_de_registro')
    visible = Kwargs.get('visible', True)

    tags_ids = Kwargs.get('tags_ids', [])
    tags_objs = []
    if tags_ids:
        from src.core.board.tags import Tags
        tags_objs = db.session.query(Tags).filter(Tags.id.in_(tags_ids)).all()

    nuevo_sitio = SitioHistorico(
        nombre_sitio=nombre_sitio,
        descripcion_breve=descripcion_breve,
        descripcion_completa=descripcion_completa,
        ciudad=ciudad,
        provincia=provincia,
        location=point,
        estado_conservacion=estado_conservacion,
        categoria=categoria,
        anio_inauguracion=anio_inauguracion,
        fecha_de_registro=fecha_de_registro,
        visible=visible,
        tags=tags_objs
    )
    
    try:
        db.session.add(nuevo_sitio)
        db.session.flush()

        id_user = Kwargs.get('id_user')
        if id_user:
            historial = HistorialModificaciones(
                sitio_id=nuevo_sitio.id,
                usuario_id=id_user,
                tipo_accion="Creación de sitio",
                fecha_hora=datetime.now(timezone.utc)
            )
            db.session.add(historial)
        
        db.session.commit()
    except Exception as e:
        print(f"Error al crear el sitio: {e}")
        db.session.rollback()
        return None
    
    return nuevo_sitio

def get_sitio(sitio_id):
    """Obtiene un sitio histórico por su ID."""
    sitio = db.session.query(SitioHistorico).filter(SitioHistorico.id == sitio_id).first()
    return sitio

def update_sitio(
    sitio_id,
    id_user,
    nombre_sitio,
    descripcion_breve,
    descripcion_completa,
    ciudad,
    provincia,
    lat,
    lng,
    estado_conservacion,
    categoria,
    anio_inauguracion,
    visible,
    tags_ids = None,
    imagenes = None
):
    """Actualiza los datos de un sitio histórico existente."""
    sitio = db.session.query(SitioHistorico).filter_by(id=sitio_id).first()
    if not sitio:
        return None
    
    # Validate unique name (case-insensitive) only if nombre_sitio changed and is not None
    if nombre_sitio and nombre_sitio != sitio.nombre_sitio:
        sitio_existente = db.session.query(SitioHistorico).filter(
            func.lower(SitioHistorico.nombre_sitio) == func.lower(nombre_sitio),
            SitioHistorico.id != sitio_id
        ).first()
        
        if sitio_existente:
            print(f"Error: Ya existe otro sitio con el nombre '{nombre_sitio}'")
            return None

    sitio.nombre_sitio = nombre_sitio
    sitio.descripcion_breve = descripcion_breve
    sitio.descripcion_completa = descripcion_completa
    sitio.ciudad = ciudad
    sitio.provincia = provincia
    estado_anterior = sitio.estado_conservacion
    tags_anteriores_ids = {tag.id for tag in sitio.tags}
    

    point = None
    if lat is not None and lng is not None:
        point = WKTElement(f'POINT({lng} {lat})', srid=4326)

    sitio.location = point
    sitio.estado_conservacion = estado_conservacion
    sitio.categoria = categoria
    sitio.anio_inauguracion = anio_inauguracion
    sitio.visible = visible


    if tags_ids is not None:
        from src.core.board.tags import Tags
        sitio.tags = db.session.query(Tags).filter(Tags.id.in_(tags_ids)).all()

    
    if imagenes:
        from src.core.board.imagenSitios import Imagen
        for img_data in imagenes:
            imagen = Imagen(
                sitio_id=sitio_id,
                nombre_archivo=img_data.get('nombre_archivo'),
                url=img_data.get('url'),
                descripcion=img_data.get('descripcion', '')
            )
            db.session.add(imagen)

    try:
        if id_user:
            now = datetime.now(timezone.utc)

            historial_generico = HistorialModificaciones(
                sitio_id=sitio_id,
                usuario_id=id_user,
                tipo_accion="Actualización de sitio",
                fecha_hora=now
            )
            db.session.add(historial_generico)

            if estado_anterior != estado_conservacion:
                historial_estado = HistorialModificaciones(
                    sitio_id=sitio_id,
                    usuario_id=id_user,
                    tipo_accion="Cambio de estado",
                    fecha_hora=now
                )
                db.session.add(historial_estado)
            
            tags_nuevos_ids = set(tags_ids) if tags_ids is not None else tags_anteriores_ids
            if tags_anteriores_ids != tags_nuevos_ids:
                historial_tags = HistorialModificaciones(
                    sitio_id=sitio_id,
                    usuario_id=id_user,
                    tipo_accion="Actualización de tags",
                    fecha_hora=now
                )
                db.session.add(historial_tags)
        
        db.session.commit()
    except Exception as e:
        print(f"Error al actualizar el sitio o crear el historial: {e}")
        db.session.rollback()

    return sitio

def delete_sitio(sitio_id, id_user):
    """Elimina un sitio histórico y registra la acción en el historial."""
    sitio = db.session.query(SitioHistorico).filter_by(id=sitio_id).first()
    if not sitio:
        return False
    try:
        if id_user:
            historial = HistorialModificaciones(
                sitio_id=sitio_id,
                usuario_id=id_user,
                tipo_accion="Eliminación de sitio",
                fecha_hora=datetime.now(timezone.utc)
            )
            db.session.add(historial)
        db.session.delete(sitio)
        db.session.commit()
        return True
    except Exception as e:
        print(f"Error al eliminar el sitio o crear el historial: {e}")
        db.session.rollback()
        return False
    

def update_imagenes_orden(sitio_id, orden_ids):
    """
    Actualiza el orden de las imágenes de un sitio específico.
    
    Args:
        sitio_id: ID del sitio (para seguridad, validar que la imagen pertenece al sitio)
        orden_ids: Lista de IDs de imágenes en el nuevo orden deseado [4, 1, 8, ...]
    """

    try:
        for index, img_id in enumerate(orden_ids):
            try:
                if isinstance(img_id, str):
                    import re
                    m = re.search(r"(\d+)", img_id)
                    img_id_int = int(m.group(1)) if m else int(img_id)
                else:
                    img_id_int = int(img_id)
            except Exception:
                print(f"Warning: No se pudo parsear img_id: {img_id}")
                continue
            
            imagen = db.session.get(Imagen, img_id_int)
        
            if imagen and imagen.sitio_id == sitio_id:
                imagen.orden = index
        
        db.session.commit()
        return True
    except Exception as e:
        print(f"Error actualizando orden: {e}")
        db.session.rollback()
        return False

def list_historial(filtros, sitio_id=None):
    """Obtiene el historial de modificaciones con filtros y paginación."""
    page = filtros.get("page", 1)
    per_page = filtros.get("per_page", 25)
    
    try:
        page = int(page)
        per_page = int(per_page)
    except (TypeError, ValueError):
        page = 1
        per_page = 25
    
    if page < 1:
        page = 1
    if per_page < 1:
        per_page = 1

    query = db.session.query(HistorialModificaciones).join(
        SitioHistorico, HistorialModificaciones.sitio
    ).join(
        Usuario, HistorialModificaciones.usuario
    ).order_by(HistorialModificaciones.fecha_hora.desc())
    
    if sitio_id:
        query = query.filter(HistorialModificaciones.sitio_id == sitio_id)

    #filtros
    usuario_nombre = filtros.get("usuario")
    if usuario_nombre:
        like = f"%{usuario_nombre}%"
        query = query.filter(or_(
            Usuario.nombre.ilike(like),
            Usuario.apellido.ilike(like)
        ))

    tipo_accion = filtros.get("accion")
    if tipo_accion:
        query = query.filter(HistorialModificaciones.tipo_accion == tipo_accion)

    def _parse_date(s):
        if not s: return None
        try:
            return datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        except ValueError:
            return None

    fecha_desde = _parse_date(filtros.get("fecha_desde"))
    fecha_hasta = _parse_date(filtros.get("fecha_hasta"))
    if fecha_desde:
        query = query.filter(HistorialModificaciones.fecha_hora >= fecha_desde)
    if fecha_hasta:
        # Para que sea inclusivo, se podría ajustar la hora al final del día, pero para UTC YYYY-MM-DD es suficiente
        query = query.filter(HistorialModificaciones.fecha_hora <= fecha_hasta)

    total = query.order_by(None).count()

    items = query.offset((page - 1) * per_page).limit(per_page).all()

    return Pagination(items, total, page, per_page)


def get_imagen(imagen_id):
    """Obtiene un objeto de imagen por su ID."""
    try:
        imagen = db.session.query(Imagen).filter(Imagen.id == imagen_id).first()
        return imagen
    except Exception as e:
        print(f"Error al obtener la imagen: {e}")
        return None


def delete_imagen(imagen_id):
    """Elimina una imagen de la base de datos por su ID."""
    try:
        imagen = db.session.query(Imagen).filter(Imagen.id == imagen_id).first()
        if not imagen:
            return False
        
        db.session.delete(imagen)
        db.session.commit()
        return True
    except Exception as e:
        print(f"Error al eliminar la imagen: {e}")
        db.session.rollback()
        return False


def set_portada(imagen_id):
    """Establece una imagen como portada de su sitio, desmarcando cualquier otra."""
    try:
        imagen = db.session.query(Imagen).filter(Imagen.id == imagen_id).first()
        if not imagen:
            return False
        
        db.session.query(Imagen).filter(
            Imagen.sitio_id == imagen.sitio_id,
            Imagen.id != imagen_id
        ).update({'es_portada': False})
        
        
        imagen.es_portada = True
        db.session.commit()
        return True
    except Exception as e:
        print(f"Error al marcar portada: {e}")
        db.session.rollback()
        return False


def unset_portada(imagen_id):
    """Desmarca una imagen como portada de su sitio."""
    try:
        imagen = db.session.query(Imagen).filter(Imagen.id == imagen_id).first()
        if not imagen:
            return False
        
        imagen.es_portada = False
        db.session.commit()
        return True
    except Exception as e:
        print(f"Error al desmarcar portada: {e}")
        db.session.rollback()
        return False

def list_sitios_portal(filtros=None):
    """
    Lista los sitios visibles para el portal público con soporte para filtros, búsqueda y ordenamiento.
    
    Filtros soportados:
    - texto: búsqueda por nombre y descripción
    - ciudad: filtro exacto por ciudad
    - provincia: filtro exacto por provincia
    - tags: lista de IDs de tags
    - estado: estado de conservación
    - orden: campo de ordenamiento (fecha, nombre, ranking)
    - direccion: asc o desc
    - page: número de página
    - per_page: elementos por página
    """
    if filtros is None:
        filtros = {}
    
    
    query = db.session.query(SitioHistorico).filter(SitioHistorico.visible.is_(True))

    # Optimización: Cargar relaciones en la misma consulta (Eager Loading)
    query = query.options(
        joinedload(SitioHistorico.imagenes),
        joinedload(SitioHistorico.tags),
        joinedload(SitioHistorico.reseñas)
    )

    
    texto = filtros.get("texto")
    if texto:
        like = f"%{texto}%"
        query = query.filter(or_(
            SitioHistorico.nombre_sitio.ilike(like),
            SitioHistorico.descripcion_breve.ilike(like)
        ))

    
    ciudad = filtros.get("ciudad")
    if ciudad:
        query = query.filter(SitioHistorico.ciudad.ilike(f"%{ciudad}%"))

    
    provincia = filtros.get("provincia")
    if provincia:
        query = query.filter(SitioHistorico.provincia == provincia)

    
    estado_str = filtros.get("estado")
    if estado_str:
        estado_enum = next((e for e in EstadoConservacionEnum if e.value == estado_str), None)
        if estado_enum:
            query = query.filter(SitioHistorico.estado_conservacion == estado_enum)

    tags = filtros.get("tags")
    if tags:
        listado = [SitioHistorico.tags.any(Tags.id == tag_id) for tag_id in tags]
        query = query.filter(and_(*listado))

    # Filtro por favoritos
    if filtros.get("solo_favoritos") and filtros.get("user_id"):
        query = query.join(SitioHistorico.favorited_by).filter(Usuario.id == filtros.get("user_id"))
        

    # Ordenamiento
    orden_raw = filtros.get("orden", "fecha")
    direccion = filtros.get("direccion", "desc")
    
    if orden_raw == "fecha":
        col = SitioHistorico.fecha_de_registro
    elif orden_raw == "nombre":
        col = SitioHistorico.nombre_sitio
    elif orden_raw == "ranking":
        col = get_promedio_reseñas()
    else:
        col = SitioHistorico.fecha_de_registro

    
    query = query.order_by(col.asc() if direccion == "asc" else col.desc())

    # Paginación
    page = filtros.get("page", 1)
    per_page = filtros.get("per_page", 6)
    
    try:
        page = int(page)
        per_page = int(per_page)
    except (TypeError, ValueError):
        page = 1
        per_page = 6
    
    if page < 1:
        page = 1
    if per_page < 1:
        per_page = 6
    if per_page > 50:  
        per_page = 50

    total = query.order_by(None).count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()

    return Pagination(items, total, page, per_page)


def get_all_tags():
    """
    Obetener todos los tags disponibles.
    """
    try:
        tags = db.session.query(Tags).all()
        return tags
    except Exception as e:
        print(f"Error al obtener tags: {e}")
        return []
    

def get_sitio_by_id_portal(id: int):
    """
    Obtiene un sitio histórico por su ID para el portal público.
    Solo devuelve el sitio si está marcado como visible.
    SQLAlchemy cargará las relaciones (imágenes, tags, etc.) 
    de forma diferida cuando se necesiten.
    """
    try:
        return db.session.query(SitioHistorico).filter_by(id=id, visible=True).first()
    except Exception as e:
        db.session.rollback()
        raise e

def get_sitios_by_location(lat, lon, radio):
    """
    Obtiene sitios históricos dentro de un radio específico alrededor de una ubicación dada.
    Devuelve objetos completos de SitioHistorico para que puedan ser serializados en el endpoint.
    """
    center = WKTElement(f"POINT({lon} {lat})", srid=4326)
    sitios = db.session.query(SitioHistorico).filter(
        SitioHistorico.visible.is_(True),
        geofunctions.ST_DWithin(
            SitioHistorico.location.cast(Geography),
            center,
            radio
        )
    ).all()

    return sitios


def get_resenas_by_sitio(sitio_id: int):
    """
    Obtiene todas las reseñas aprobadas de un sitio histórico específico.
    Solo devuelve reseñas con estado Aprobada para mostrar en el portal público.
    
    Args:
        sitio_id: ID del sitio histórico
        
    Returns:
        Lista de objetos Reseñas aprobadas ordenadas por fecha (más reciente primero)
    """
    try:
        resenas = db.session.query(Reseñas).filter(
            Reseñas.sitio_id == sitio_id,
            Reseñas.estado == ReseñaEstado.Aprobada
        ).order_by(Reseñas.fecha_creacion.desc()).all()
        
        return resenas
    except Exception as e:
        print(f"Error al obtener reseñas del sitio {sitio_id}: {e}")
        db.session.rollback()
        return []


def get_resenas_by_usuario(usuario_email: str):
    """
    Obtiene todas las reseñas de un usuario específico (por email).
    Devuelve todas las reseñas del usuario independientemente del estado.
    
    Args:
        usuario_email: Email del usuario
        
    Returns:
        Lista de objetos Reseñas del usuario ordenadas por fecha (más reciente primero)
    """
    try:
        # Join con la tabla Usuario para filtrar por email
        resenas = db.session.query(Reseñas).join(
            Usuario, Reseñas.usuario_id == Usuario.id
        ).filter(
            Usuario.email == usuario_email
        ).order_by(Reseñas.fecha_creacion.desc()).all()
        
        return resenas
    except Exception as e:
        print(f"Error al obtener reseñas del usuario {usuario_email}: {e}")
        db.session.rollback()
        return []

def get_promedio_reseñas():
    """
    Calcula el promedio de calificaciones de reseñas aprobadas para un sitio.
    
    Devuelve:
        float: Promedio de calificación (0.0 si no hay reseñas)
    """
    try:
        subquery = db.session.query(func.avg(Reseñas.clasificacion)).filter(
            Reseñas.sitio_id == SitioHistorico.id,
            Reseñas.estado == ReseñaEstado.Aprobada
        ).correlate(SitioHistorico).scalar_subquery()
        
        return func.coalesce(subquery, 0.0)
    except Exception as e:
        print(f"Error al calcular promedio de reseñas: {e}")
        return 0.0

def get_usuario_by_email(email: str):
    """
    Obtiene un usuario por su email.
    """
    try:
        usuario = db.session.query(Usuario).filter(Usuario.email == email).first()
        return usuario
    except Exception as e:
        print(f"Error al obtener usuario por email {email}: {e}")
        db.session.rollback()
        return None

def get_resena_by_id(resena_id: int):
    """
    Obtiene una reseña por su ID.
    """
    try:
        resena = db.session.query(Reseñas).filter(Reseñas.id == resena_id).first()
        return resena
    except Exception as e:
        print(f"Error al obtener reseña por ID {resena_id}: {e}")
        db.session.rollback()
        return None

def is_favorited(usuario: Usuario, sitio: SitioHistorico) -> bool:
    """
    Verifica si un sitio está en los favoritos de un usuario.
    """
    return sitio in usuario.sitios_favoritos

def add_to_favorites(usuario: Usuario, sitio: SitioHistorico):
    """
    Añade un sitio a los favoritos de un usuario.
    """
    if not is_favorited(usuario, sitio):
        usuario.sitios_favoritos.append(sitio)
        try:
            db.session.commit()
        except Exception as e:
            print(f"Error al añadir a favoritos: {e}")
            db.session.rollback()

def remove_from_favorites(usuario: Usuario, sitio: SitioHistorico):
    """
    Elimina un sitio de los favoritos de un usuario.
    """
    if is_favorited(usuario, sitio):
        usuario.sitios_favoritos.remove(sitio)
        try:
            db.session.commit()
        except Exception as e:
            print(f"Error al eliminar de favoritos: {e}")
            db.session.rollback()
            return False
    return True