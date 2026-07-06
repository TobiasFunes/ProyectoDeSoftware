from datetime import datetime, timezone
from src.core.board.flags import AdminFlag, FlagEstado
from src.core.database import db

def listar_flags():
    """Obtiene todas las flags administrativas y formatea su nombre para visualización."""
    flags = db.session.query(AdminFlag).all()
    
    # Formatear nombres para mostrar
    for flag in flags:
        # Formatear nombre: primera letra mayúscula y reemplazar _ por espacios
        flag.nombre_formateado = flag.nombre.replace('_', ' ').title()
        if flag.nombre_formateado == "Permitir Nuevas Resenas":
            flag.nombre_formateado = "Permitir Nuevas Reseñas"
    
    return flags

def obtener_flag_por_nombre(nombre: str):
    """Obtiene una flag específica por su nombre"""
    try:
        return db.session.query(AdminFlag).filter_by(nombre=nombre).first()
    except Exception as e:
        db.session.rollback()
        raise e

def toggle_flag(nombre: str, usuario: str = "desconocido", mensaje_mantenimiento: str = None, confirmar: bool = False) -> dict:
    """
    Cambia el estado de una flag (ON/OFF) y realiza validaciones.

    Args:
        nombre (str): El nombre de la flag a cambiar.
        usuario (str): El usuario que realiza la acción.
        mensaje_mantenimiento (str, optional): Mensaje requerido si se activa una flag de mantenimiento.
        confirmar (bool): Confirmación explícita requerida para activar el modo mantenimiento.
    Returns:
        dict: Un diccionario con el resultado de la operación (éxito, mensaje, estado).
    """
    # Buscar la flag por nombre
    flag = obtener_flag_por_nombre(nombre)
    if not flag:
        return {"success": False, "message": f"Flag '{nombre}' no encontrada", "flag_estado": None}
    
    # Determinar nuevo estado
    nuevo_estado = FlagEstado.ON if flag.estado == FlagEstado.OFF else FlagEstado.OFF
    es_flag_mantenimiento = "mantenimiento" in nombre.lower()
    
    # Validaciones para flags de mantenimiento al activarlas
    if nuevo_estado == FlagEstado.ON and es_flag_mantenimiento:
        # Validar que se proporcione mensaje
        if not mensaje_mantenimiento or not mensaje_mantenimiento.strip():
            return {
                "success": False, 
                "message": "El mensaje de mantenimiento es obligatorio al activar el modo mantenimiento",
                "flag_estado": flag.estado.name
            }
        
        # Validar longitud máxima del mensaje (500 caracteres)
        if len(mensaje_mantenimiento) > 500:
            return {
                "success": False,
                "message": f"El mensaje de mantenimiento excede el límite de 500 caracteres (actual: {len(mensaje_mantenimiento)})",
                "flag_estado": flag.estado.name
            }
        
        # Validar confirmación explícita
        if not confirmar:
            return {
                "success": False,
                "message": "Se requiere confirmación explícita para activar el modo mantenimiento",
                "flag_estado": flag.estado.name
            }
    
    # Realizar el cambio
    estado_anterior = flag.estado.name
    flag.estado = nuevo_estado
    
    # Guardar mensaje solo cuando se activa (OFF → ON), borrarlo cuando se desactiva (ON → OFF)
    if nuevo_estado == FlagEstado.ON:
        # Al activar: guardar mensaje si se proporciona (obligatorio para mantenimiento, opcional para otros)
        flag.mensaje_mantenimiento = mensaje_mantenimiento if mensaje_mantenimiento and mensaje_mantenimiento.strip() else None
    else:
        # Al desactivar: limpiar mensaje
        flag.mensaje_mantenimiento = None
    
    flag.ultima_modificacion_usuario = usuario
    flag.ultima_modificacion_fecha = datetime.now(timezone.utc)
    
    try:
        db.session.commit()
        
        # Generar mensaje de éxito
        accion = "activado" if nuevo_estado == FlagEstado.ON else "desactivado"
        mensaje_base = f"Flag '{nombre}' {accion} exitosamente por {usuario}"
        
        if nuevo_estado == FlagEstado.ON and es_flag_mantenimiento:
            mensaje_completo = f"{mensaje_base}. Mensaje: '{mensaje_mantenimiento}'"
        else:
            mensaje_completo = mensaje_base
            
        return {
            "success": True,
            "message": mensaje_completo,
            "flag_estado": nuevo_estado.name,
            "estado_anterior": estado_anterior
        }
        
    except Exception as e:
        db.session.rollback()
        return {
            "success": False,
            "message": f"Error al actualizar la flag: {str(e)}",
            "flag_estado": estado_anterior
        }