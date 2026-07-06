from flask import Blueprint, jsonify, request
from src.core import board
from src.core.database import db
from src.core.board.reseñas import Reseñas
from datetime import datetime, timezone
import traceback

bp_resenas_api = Blueprint("resenas_api", __name__, url_prefix="/api/portal/resenas")

@bp_resenas_api.get('/sitio/<int:sitio_id>')
def get_resenas_sitio(sitio_id):
    """
    Endpoint para obtener las reseñas aprobadas de un sitio histórico.
    Solo se muestran las reseñas con estado 'Aprobada'.
    
    Path params:
    - sitio_id: ID del sitio histórico
    
    Returns:
        JSON con lista de reseñas aprobadas del sitio
    """
    try:
        resenas = board.get_resenas_by_sitio(sitio_id)
        
        resenas_json = []
        for resena in resenas:
            resena_dict = resena.to_dict(include_sitio=False)
            resenas_json.append(resena_dict)
        
        return jsonify({
            "resenas": resenas_json,
            "total": len(resenas_json),
            "sitio_id": sitio_id
        })
    except Exception as e:
        print(f"Ha ocurrido un error en el endpoint /api/portal/resenas/sitio/{sitio_id}:")
        traceback.print_exc()
        return jsonify({
            "error": "Error interno del servidor.",
            "detalle": str(e)
        }), 500

@bp_resenas_api.post('/new')
def create_reseña():
    """
    Endpoint para crear una nueva reseña.
    Recibe los datos de la reseña en formato JSON.
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "No se recibieron datos JSON."}), 400
    
    required_fields = ['clasificacion', 'contenido', 'sitio_id', 'usuario_id']
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        return jsonify({"error": f"Faltan campos requeridos: {', '.join(missing_fields)}"}), 400

    try:
        nueva_reseña = Reseñas(
            clasificacion=data['clasificacion'],
            contenido=data['contenido'],
            sitio_id=data['sitio_id'],
            usuario_id=data['usuario_id'],
            fecha_creacion=datetime.now(timezone.utc)
        )

        db.session.add(nueva_reseña)
        db.session.commit()

        return jsonify({
            "message": "Reseña creada exitosamente. Queda pendiente de aprobación.",
            "reseña": nueva_reseña.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        print(f"Ha ocurrido un error en el endpoint POST /api/portal/reseñas:")
        traceback.print_exc()
        return jsonify({
            "error": "Error interno del servidor al crear la reseña.",
            "detalle": str(e)
        }), 500

@bp_resenas_api.delete('/delete/<int:resena_id>/<string:usuario_email>')
def delete_reseña_usuario(resena_id, usuario_email):
    """
    Endpoint para que un usuario elimine su propia reseña.
    
    Path params:
    - resena_id: ID de la reseña a eliminar
    - usuario_email: Email del usuario que solicita la eliminación
    
    Returns:
        JSON con mensaje de éxito o error
    """
    try:
        resena = board.get_resena_by_id(resena_id)
        if not resena:
            traceback.print_exc()
            return jsonify({"error": "Reseña no encontrada."}), 404
        
        if resena.usuario.email != usuario_email:
            return jsonify({"error": "No autorizado para eliminar esta reseña."}), 403
        
        db.session.delete(resena)
        db.session.commit()
        
        return jsonify({"message": "Reseña eliminada exitosamente."}), 200

    except Exception as e:
        db.session.rollback()
        print(f"Ha ocurrido un error en el endpoint /api/portal/resenas/usuario/delete/{resena_id}/{usuario_email}:")
        traceback.print_exc()
        return jsonify({
            "error": "Error interno del servidor al eliminar la reseña.",
            "detalle": str(e)
        }), 500

@bp_resenas_api.get('/usuario/<string:usuario_email>')
def get_resenas_usuario(usuario_email):
    """
    Endpoint para obtener todas las reseñas de un usuario específico.
    Incluye reseñas en cualquier estado (Pendiente, Aprobada, Rechazada).
    
    Path params:
    - usuario_email: Email del usuario
    
    Returns:
        JSON con lista de todas las reseñas del usuario
    """
    try:
        resenas = board.get_resenas_by_usuario(usuario_email)
        
        resenas_json = []
        for resena in resenas:
            resena_dict = resena.to_dict(include_sitio=True)
            resenas_json.append(resena_dict)
        
        return jsonify({
            "resenas": resenas_json,
            "total": len(resenas_json),
            "usuario": usuario_email
        })
    except Exception as e:
        print(f"Ha ocurrido un error en el endpoint /api/portal/resenas/usuario/{usuario_email}:")
        traceback.print_exc()
        return jsonify({
            "error": "Error interno del servidor.",
            "detalle": str(e)
        }), 500
