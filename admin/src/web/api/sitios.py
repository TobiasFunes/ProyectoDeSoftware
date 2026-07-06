from flask import Blueprint, jsonify, request
from ...core.board import list_sitios_portal, get_all_tags
from ...core.board import get_sitio_by_id_portal
from ...core.board.sitios import SitioHistorico
from ...core.database import db
from src.core  import board
import traceback
from src.web.schemas.sitio import sitio_schema
from src.web.helpers import convert_imagenes_to_presigned
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

bp_portal_api = Blueprint("portal_api", __name__, url_prefix="/api/portal")

@bp_portal_api.get('/sitios')
def get_sitios():
    """
    Endpoint para que el frontend del portal público obtenga la lista de sitios.
    Los sitios se devuelven paginados con soporte para filtros, búsqueda y ordenamiento.
    
    Query params:
    - page: número de página (default: 1)
    - per_page: elementos por página (default: 9, max: 50)
    - texto: búsqueda por nombre y descripción
    - ciudad: filtro por ciudad
    - provincia: filtro por provincia
    - estado: estado de conservación
    - tags: IDs de tags
    - orden: campo de orden (fecha, nombre, ranking) - default: fecha
    - direccion: dirección del orden (asc, desc) - default: desc
    - solo_favoritos: filtrar solo favoritos del usuario (true/false)
    """
    try:
        user_id = None
        try:
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
            if user_id:
                user_id = int(user_id)
        except Exception:
            pass

        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 9, type=int)

        
        filtros = {
            'page': page,
            'per_page': per_page,
            'texto': request.args.get('texto'),
            'ciudad': request.args.get('ciudad'),
            'provincia': request.args.get('provincia'),
            'estado': request.args.get('estado'),
            'orden': request.args.get('orden', 'fecha'),
            'direccion': request.args.get('direccion', 'desc'),
            'solo_favoritos': request.args.get('solo_favoritos') == 'true',
            'user_id': user_id
        }

        tags_str = request.args.get('tags', '')
        if tags_str:
            try:
                tags_ids = [int(tid.strip()) for tid in tags_str.split(',') if tid.strip().isdigit()]
                if tags_ids:
                    filtros['tags'] = tags_ids
            except ValueError:
                pass

        
        paginacion = list_sitios_portal(filtros)

        
        sitios_json = []
        for sitio in paginacion.items:
            sitio_dict = sitio.to_dict()
            
            
            imagenes_info = []
            if sitio.imagenes:
                imagenes_info = [{
                    'id': img.id,
                    'url': img.url,
                    'nombre_archivo': img.nombre_archivo,
                    'descripcion': img.descripcion,
                    'es_portada': img.es_portada
                } for img in sitio.imagenes]
                # Convertir todas las URLs de MinIO a URLs presignadas
                convert_imagenes_to_presigned(imagenes_info)
            
            sitio_dict['imagenes'] = imagenes_info
            
            
            portada = next((img for img in imagenes_info if img['es_portada']), None)
            
            sitio_dict['imagen_portada'] = portada
            
            sitios_json.append(sitio_dict)

        return jsonify({
            "sitios": sitios_json,
            "page": paginacion.page,
            "per_page": paginacion.per_page,
            "total": paginacion.total,
            "pages": paginacion.pages,
            "has_next": paginacion.has_next,
            "has_prev": paginacion.has_prev
        })
    except Exception as e:
        
        print("Ha ocurrido un error en el endpoint /api/portal/sitios:")
        traceback.print_exc()  
        return jsonify({"error": "Error interno del servidor. Revise los logs para más detalles.", "detalle": str(e)}), 500


@bp_portal_api.get('/filtros')
def get_filtros():
    """
    Endpoint para obtener las opciones disponibles para los filtros.
    Retorna: provincias, tags y estados de conservación.
    Nota: ciudad es texto libre, no se retorna listado.
    """
    try:
        
        provincias_list = [
            'Buenos Aires', 'Catamarca', 'Chaco', 'Chubut', 'Córdoba',
            'Corrientes', 'Entre Ríos', 'Formosa', 'Jujuy', 'La Pampa',
            'La Rioja', 'Mendoza', 'Misiones', 'Neuquén', 'Río Negro',
            'Salta', 'San Juan', 'San Luis', 'Santa Cruz', 'Santa Fe',
            'Santiago del Estero', 'Tierra del Fuego', 'Tucumán'
        ]

        
        tags = get_all_tags()
        tags_list = sorted([{'id': tag.id, 'nombre': tag.nombre} for tag in tags], key=lambda x: x['nombre'])

        
        from ...core.board.enums import EstadoConservacionEnum
        estados_list = [{'value': estado.value, 'label': estado.value} for estado in EstadoConservacionEnum]

        return jsonify({
            'provincias': provincias_list,
            'tags': tags_list,
            'estados': estados_list
        })
    except Exception as e:
        print("Ha ocurrido un error en el endpoint /api/portal/filtros:")
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor.", "detalle": str(e)}), 500
    


@bp_portal_api.get('/sitios/<int:sitio_id>')
def get_sitio_detalle(sitio_id):
    """
    Endpoint para obtener los detalles completos de un sitio histórico.
    """
    try:
        sitio = get_sitio_by_id_portal(sitio_id)

        if not sitio:
            return jsonify({"error": "Sitio no encontrado o no está visible."}), 404
        try:
            sitio_dict = sitio.to_dict(full_detail=True)
            
            # Procesar imágenes para URLs presignadas
            if 'imagenes' in sitio_dict and sitio_dict['imagenes']:
                convert_imagenes_to_presigned(sitio_dict['imagenes'])
                
                # Actualizar imagen de portada
                portada = next((img for img in sitio_dict['imagenes'] if img.get('es_portada')), None)
                sitio_dict['imagen_portada'] = portada

        except Exception as serialization_error:
            print(f"Error al serializar el sitio ID {sitio_id}: {serialization_error}")
            traceback.print_exc()
            return jsonify({"error": "Error al procesar los datos del sitio."}), 500

        return jsonify(sitio_dict)

    except Exception as e:
        print(f"Ha ocurrido un error en el endpoint /api/portal/sitios/{sitio_id}:")
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor.", "detalle": str(e)}), 500
    
@bp_portal_api.post('/sitios/location')
def get_sitios_by_location_api():
    """
    Endpoint para obtener los sitios históricos dentro de un radio específico
    alrededor de unas coordenadas dadas (latitud y longitud).
    
    Body params (JSON):
    - latitud: latitud del centro (requerido)
    - longitud: longitud del centro (requerido)
    - radio: radio en metros (default: 5000)
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No se recibió datos JSON."}), 400
            
        lat = data.get('latitud')
        lon = data.get('longitud')
        radio = data.get('radio', 5000) 

        if lat is None or lon is None:
            return jsonify({"error": "Parámetros 'latitud' y 'longitud' son requeridos."}), 400

        sitios = board.get_sitios_by_location(lat, lon, radio)
        
        sitios_list = [sitio.to_dict() for sitio in sitios]

        return jsonify({"sitios": sitios_list}), 200
    except Exception as e:
        print("Ha ocurrido un error en el endpoint /api/portal/sitios/location:")
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor.", "detalle": str(e)}), 500