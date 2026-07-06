from flask import Blueprint, jsonify
from src.core.models.usuario import Usuario
from src.core import auth
from src.core import board
from src.core.database import db
from src.web.helpers import convert_imagenes_to_presigned
from flask_jwt_extended import jwt_required, get_jwt_identity
import traceback

bp_user_api = Blueprint("user_api", __name__, url_prefix="/api/user")

@bp_user_api.get('/session')
@jwt_required()
def get_current_user_session():
    """
    Endpoint para obtener los datos del usuario de la sesión actual.
    Esto permite al frontend (Vue) saber quién está logueado y mostrar sus datos.
    """
    
    user_id = get_jwt_identity()

    if not user_id:
        return jsonify({"error": "No autorizado", "authenticated": False}), 401

    usuario = auth.find_user_by_id(user_id)

    if not usuario:
        return jsonify({"error": "Usuario de sesión no encontrado", "authenticated": False}), 404

    return jsonify({
        "authenticated": True,
        "user": usuario.to_dict()
    })

@bp_user_api.get('/test-connection')
def test_connection():
    """
    Un endpoint simple y público para verificar que el frontend
    puede comunicarse con el backend. No requiere autenticación.
    """
    return jsonify({"message": "¡Conexión con el backend de Flask exitosa!"})

@bp_user_api.post('/favorites/<int:sitio_id>/<string:user_email>')
def toggle_favorite(sitio_id, user_email):
    """
    Endpoint para añadir o quitar un sitio de los favoritos de un usuario.
    El usuario se identifica por el ID en la URL y se valida con el token JWT.
    """

    usuario = board.get_usuario_by_email(user_email)
    if not usuario:
        return jsonify({"error": "Usuario no encontrado"}), 404

    # Usamos get_sitio_by_id_portal para asegurar que el sitio sea público
    sitio = board.get_sitio_by_id_portal(sitio_id)
    if not sitio:
        return jsonify({"error": "Sitio no encontrado"}), 404

    # Verificar si el sitio ya está en favoritos
    is_favorited = board.is_favorited(usuario, sitio)

    if is_favorited:
        # Si ya es favorito, lo quitamos
        board.remove_from_favorites(usuario, sitio)
        return jsonify({"message": "Sitio eliminado de favoritos", "is_favorited": False}), 200
    else:
        # Si no es favorito, lo añadimos
        board.add_to_favorites(usuario, sitio)
        return jsonify({"message": "Sitio añadido a favoritos", "is_favorited": True}), 200

## Defini un nuevo endpoint para obtener las reseñas del usuario logueado
## Nota Bau, de este modo no es necesario pasar el email por path param

@bp_user_api.get('/favorites/<string:user_email>')
def get_user_favorites(user_email):
    """
    Endpoint para obtener la lista de sitios favoritos del usuario logueado.
    El usuario se identifica a través del token JWT.
    """

    usuario = board.get_usuario_by_email(user_email)
    if not usuario:
        return jsonify({"error": "Usuario no encontrado"}), 404

    try:
        # Gracias a la relación many-to-many, podemos acceder directamente
        # a la lista de sitios favoritos del objeto usuario.
        sitios_favoritos = usuario.sitios_favoritos
        
        # Convertimos cada objeto SitioHistorico a un diccionario para la respuesta JSON.
        favoritos_json = []

        for sitio in sitios_favoritos:
            # Hay que presignar las imagenes que se obtienen de MinIO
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
                convert_imagenes_to_presigned(imagenes_info)
            
            sitio_dict['imagenes'] = imagenes_info
        
            portada = next((img for img in imagenes_info if img['es_portada']), None)
            
            sitio_dict['imagen_portada'] = portada

            favoritos_json.append(sitio_dict)
        
        return jsonify({
            "favoritos": favoritos_json,
            "total": len(favoritos_json)
        })
    except Exception as e:
        print(f"Ha ocurrido un error en el endpoint /api/user/favorites para el usuario ID {usuario.id}:")
        traceback.print_exc()
        return jsonify({"error": "Error interno del servidor al obtener los favoritos."}), 500