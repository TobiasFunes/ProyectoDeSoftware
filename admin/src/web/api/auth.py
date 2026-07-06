from flask import Blueprint, jsonify, request
from src.core import auth
from flask_jwt_extended import create_access_token, set_access_cookies, get_jwt_identity, jwt_required, unset_jwt_cookies

bp_auth_api = Blueprint("auth_api", __name__, url_prefix="/api/api")

# Obtener datos de autenticación después del login de Google
@bp_auth_api.get("/google/auth_data/<temp_token>")
def get_google_auth_data(temp_token):
    """
    Endpoint para obtener los datos de autenticación usando un token temporal.
    El token solo se puede usar una vez.
    """
    from flask import current_app
    
    # Verificar si existe el diccionario de tokens temporales
    if not hasattr(current_app, 'temp_auth_data'):
        return jsonify({"error": "No auth data found"}), 404
    
    # Obtener y eliminar los datos (solo se pueden usar una vez)
    auth_data = current_app.temp_auth_data.pop(temp_token, None)
    
    if auth_data:
        print(f"[API] Datos de autenticación recuperados para token: {temp_token[:20]}...")
        return jsonify(auth_data), 200
    else:
        print(f"[API] Token temporal no encontrado o ya usado: {temp_token[:20]}...")
        return jsonify({"error": "No auth data found"}), 404

# Login con el Token
@bp_auth_api.post("/login_jwt")
def login_jwt():
    data = request.get_json()
    email = data["email"]
    password = data["password"]

    user = auth.check_user(email, password)

    if user:
        access_token = create_access_token(identity=user.id)
        response = jsonify()
        set_access_cookies(response, access_token)
        return response, 201
    else:
        return jsonify(message="Unauthorized"), 401

# Obtener el usuario de la aplicación pública por medio del Token
@bp_auth_api.get("/user_jwt")
@jwt_required()
def user_jwt():
    try:
        current_user_id = get_jwt_identity()
        user = auth.find_user_by_id(current_user_id)
        
        if user:
            user_dict = user.to_dict()
            return jsonify(user_dict), 200
        else:
            return jsonify(message="User not found"), 404
    except Exception as e:
        print(f"!!!!!!! ERROR EN user_jwt: {e}") 
        import traceback
        traceback.print_exc()
        return jsonify(message=f"Internal server error: {str(e)}"), 500

# Desloguearse con el Token
@bp_auth_api.get("/logout_jwt")
def logout_jwt():
    response = jsonify()
    unset_jwt_cookies(response)
    return response, 200