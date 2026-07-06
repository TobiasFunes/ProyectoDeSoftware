from flask import Blueprint, jsonify, current_app, make_response
from flask import render_template, request, redirect, session, url_for, flash
from flask_jwt_extended import create_access_token, set_access_cookies
import requests, json
from oauthlib.oauth2 import WebApplicationClient
from src.core import auth

# Configuración de Google
GOOGLE_DISCOVERY_URL = "https://accounts.google.com/.well-known/openid-configuration"

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

# --- RUTAS NORMALES ---
@auth_bp.get("/")
def login():
    return render_template("login/login.html")

@auth_bp.get("/bienvenida")
def login_bienvenida():
    email = request.args.get("email")
    name = request.args.get("given_name")
    return render_template("login/bienvenida.html", email=email, given_name=name)

@auth_bp.post("/authenticate")
def authenticate():
    params = request.form
    user = auth.check_user(params["email"], params["password"])
    if not user:
        flash("Usuario o Contraseña incorrecta.", "error")
        return redirect(url_for("auth.login"))

    if user.bloqueado:
        flash("Usuario bloqueado. Contacte a un administrador.", "error")
        return redirect(url_for("auth.login"))

    session["user"] = user.email
    flash("Has iniciado sesión correctamente.", "success")
    return redirect(url_for("home"))

@auth_bp.get("/logout")
def logout():
    if session.get("user"):
        session.pop("user")
        session.clear()
        flash("Has cerrado sesión correctamente.", "success")
    else:
        flash("No has iniciado sesión.", "error")
    return redirect(url_for("auth.login"))

# --- OAUTH GOOGLE ---

def get_google_provider_cfg():
    return requests.get(GOOGLE_DISCOVERY_URL).json()

@auth_bp.get("/google/login")
def login_google():
    """Inicia el flujo de autenticación con Google."""
    # 1. Obtener configuración
    client_id = current_app.config["GOOGLE_CLIENT_ID"]
    client = WebApplicationClient(client_id)
    google_provider_cfg = get_google_provider_cfg()
    authorization_endpoint = google_provider_cfg["authorization_endpoint"]

    # 2. Generar URL de redirección DINÁMICA y SEGURA
    # Usamos url_for para asegurar que coincida con la del callback
    # _scheme='https' es vital para que Google no rechace la petición
    redirect_uri = url_for("auth.login_callback", _external=True, _scheme="https")

    # Debug para verificar qué URL se está generando
    print(f"GOOGLE LOGIN - Redirect URI generada: {redirect_uri}")

    request_uri = client.prepare_request_uri(
        authorization_endpoint,
        redirect_uri=redirect_uri,
        scope=["openid", "email", "profile"],
    )
    return redirect(request_uri)

@auth_bp.get("/google/callback")
def login_callback():
    """Procesa la respuesta de Google."""
    
    # Manejo de error si el usuario cancela en la pantalla de Google
    if request.args.get("error"):
        flash("Autenticación cancelada.", "error")
        return redirect(url_for("auth.login"))

    # 1. Configuración
    client_id = current_app.config["GOOGLE_CLIENT_ID"]
    client_secret = current_app.config["GOOGLE_CLIENT_SECRET"]
    client = WebApplicationClient(client_id)
    
    code = request.args.get("code")
    google_provider_cfg = get_google_provider_cfg()
    token_endpoint = google_provider_cfg["token_endpoint"]

    # 2. Reconstruir la URL EXACTAMENTE IGUAL al paso anterior
    redirect_uri = url_for("auth.login_callback", _external=True, _scheme="https")

    # Preparar la petición de canje de token
    token_url, headers, body = client.prepare_token_request(
        token_endpoint,
        authorization_response=request.url,
        redirect_url=redirect_uri,
        code=code,
    )

    # 3. Ejecutar petición protegida (TRY/EXCEPT para evitar Error 500)
    try:
        token_response = requests.post(
            token_url,
            headers=headers,
            data=body,
            auth=(client_id, client_secret),
        )

        # Verificar si Google nos rechazó (ej. redirect_uri_mismatch)
        if token_response.status_code != 200:
            print(f"ERROR GOOGLE: {token_response.text}")
            flash("Error de comunicación con Google (Token inválido).", "error")
            return redirect(url_for("auth.login"))

        # Procesar el token exitoso
        client.parse_request_body_response(json.dumps(token_response.json()))

        # Obtener datos del usuario
        userinfo_endpoint = google_provider_cfg["userinfo_endpoint"]
        uri, headers, body = client.add_token(userinfo_endpoint)
        userinfo_response = requests.get(uri, headers=headers, data=body)
        
        user_info = userinfo_response.json()
        
    except Exception as e:
        print(f"EXCEPCIÓN EN LOGIN GOOGLE: {e}")
        flash("Ocurrió un error interno al procesar el ingreso.", "error")
        return redirect(url_for("auth.login"))

    # 4. Validar Email
    if user_info.get("email_verified"):
        users_email = user_info["email"]
        users_name = user_info["given_name"]
        users_lastname = user_info.get("family_name", "")
    else:
        flash("El correo de Google no está verificado.", "error")
        return redirect(url_for("auth.login"))
    
    # 5. Lógica de Usuario (Buscar o Crear)
    user = auth.find_user(users_email)
    if not user:
        # Crear usuario nuevo
        passw = str(len(users_name)) # Lógica temporal
        user = auth.create_user(email=users_email, nombre=users_name, apellido=users_lastname, password=passw, rol_id=3)

    # 6. Crear JWT
    access_token = create_access_token(identity=str(user.id))
    
    # Crear un token temporal de un solo uso para obtener los datos
    import secrets
    temp_token = secrets.token_urlsafe(32)
    
    # Guardar en la aplicación (en memoria) con expiración
    if not hasattr(current_app, 'temp_auth_data'):
        current_app.temp_auth_data = {}
    
    current_app.temp_auth_data[temp_token] = {
        'token': access_token,
        'user': {
            'id': user.id,
            'email': users_email,
            'nombre': users_name,
            'apellido': users_lastname
        }
    }
    
    target_url = current_app.config["FRONTEND_URL"]
    
    print(f"[AUTH] Token temporal generado: {temp_token[:20]}...")
    print(f"[AUTH] Redirigiendo a: {target_url}?auth_token={temp_token}")
    
    # Redirigir al frontend con el token temporal
    return redirect(f"{target_url}?auth_token={temp_token}")