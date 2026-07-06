import re
from datetime import datetime
from src.core.board.enums import EstadoConservacionEnum, CategoriaSitioEnum


def validarUsuario(data, modo_edicion=False):
    """
    Valida los datos de un usuario
    """
    errors = {}

    if not data.get("email"):
        errors["email"] = "El email es obligatorio"
    elif not re.match(r"[^@]+@[^@]+\.[^@]+", data["email"]):
        errors["email"] = "El formato del email es inválido"

    if not data.get("nombre"):
        errors["nombre"] = "El nombre es obligatorio"

    if not data.get("apellido"):
        errors["apellido"] = "El apellido es obligatorio"

    password = data.get("password", "")
    if not modo_edicion:
        if not password:
            errors["password"] = "La contraseña es obligatoria"
        elif len(password) < 6:
            errors["password"] = "La contraseña debe tener al menos 6 caracteres"
    elif password and len(password) < 6:
        errors["password"] = "Si se ingresa una nueva contraseña, debe tener al menos 6 caracteres"

    return errors

def validarSitio(form):
    """Valida los datos del formulario para crear o editar un sitio."""
    errors = []
    
    def _to_float(s):
        """Convierte una cadena a float, manejando comas y valores nulos."""
        if s is None:
            return None
        s = str(s).strip().replace(',', '.')
        if s == '' or s.lower() in ('none', 'no', 'n/a'):
            return None
        try:
            return float(s)
        except ValueError:
            return None

    nombre = (form.get('nombre_sitio') or '').strip()
    descripcion_breve = (form.get('descripcion_breve') or '').strip()
    descripcion_completa = (form.get('descripcion_completa') or '').strip()
    ciudad = (form.get('ciudad') or '').strip()
    provincia = (form.get('provincia') or '').strip()
    estado_raw = form.get('estado_conservacion')
    categoria_raw = form.get('categoria')
    anio_raw = form.get('anio_inauguracion')
    lat_raw = form.get('lat') or form.get('latitud') or ''
    lng_raw = form.get('lng') or form.get('longitud') or ''

    if not nombre: errors.append('El nombre del sitio es obligatorio.')
    if not descripcion_breve: errors.append('La descripción breve es obligatoria.')
    if not descripcion_completa: errors.append('La descripción completa es obligatoria.')
    if not ciudad: errors.append('La ciudad es obligatoria.')
    if not provincia: errors.append('La provincia es obligatoria.')

    lat = _to_float(lat_raw)
    lng = _to_float(lng_raw)
    if lat is None or lng is None:
        errors.append('Debes seleccionar coordenadas en el mapa.')

    estado_enum = None
    if not estado_raw:
        errors.append('El estado de conservación es obligatorio.')
    elif estado_raw in EstadoConservacionEnum.__members__:
        estado_enum = EstadoConservacionEnum[estado_raw]
    else:
        errors.append('Estado de conservación inválido.')

    categoria_enum = None
    if not categoria_raw:
        errors.append('La categoría es obligatoria.')
    elif categoria_raw in CategoriaSitioEnum.__members__:
        categoria_enum = CategoriaSitioEnum[categoria_raw]
    else:
        errors.append('Categoría inválida.')

    anio_inauguracion = None
    if not anio_raw:
        errors.append('El año de inauguración es obligatorio.')
    else:
        try:
            anio_inauguracion = int(anio_raw)
            if anio_inauguracion < 0 or anio_inauguracion > datetime.now().year:
                errors.append('El año de inauguración es inválido.')
        except ValueError:
            errors.append('El año de inauguración debe ser un número entero.')

    return locals(), errors

def validarTag(data, tag_existente=None):
    """
    Valida los datos de un tag
    - data: diccionario con los datos del tag
    - tag_existente: tag actual (para edición) o None (para creación)
    """
    errors = {}
    
    # Validar nombre
    nombre = data.get("nombre", "").strip()
    if not nombre:
        errors["nombre"] = "El nombre del tag es obligatorio"
    elif not (3 <= len(nombre) <= 50):
        errors["nombre"] = "El nombre del tag debe tener entre 3 y 50 caracteres"
    else:
        # Validar unicidad del nombre (case-insensitive)
        from src.core.tags.Tags import obtener_tag_por_nombre_case_insensitive
        tag_duplicado = obtener_tag_por_nombre_case_insensitive(nombre)
        if tag_duplicado and (not tag_existente or tag_duplicado.id != tag_existente.id):
            errors["nombre"] = "Ya existe un tag con ese nombre"
    
    # Validar/generar slug
    slug = data.get("slug", "").strip()
    if not slug:
        # Generar slug automáticamente desde el nombre
        slug = generar_slug_desde_nombre(nombre)
        data["slug"] = slug  # Actualizar el diccionario con el slug generado
    
    # Validar formato del slug
    if slug:
        if not re.match(r'^[a-z0-9-]+$', slug):
            errors["slug"] = "El slug solo puede contener letras minúsculas, números y guiones"
        elif slug.startswith('-') or slug.endswith('-'):
            errors["slug"] = "El slug no puede empezar ni terminar con guión"
        elif '--' in slug:
            errors["slug"] = "El slug no puede contener guiones consecutivos"
        else:
            # Validar unicidad del slug
            from src.core.tags.Tags import obtener_tag_por_slug
            tag_duplicado_slug = obtener_tag_por_slug(slug)
            if tag_duplicado_slug and (not tag_existente or tag_duplicado_slug.id != tag_existente.id):
                errors["slug"] = "Ya existe un tag con ese slug"
    
    return errors

def generar_slug_desde_nombre(nombre):
    """Genera un slug válido desde el nombre del tag"""
    if not nombre:
        return ""
    
    import unicodedata
    
    # Convertir a minúsculas y normalizar caracteres unicode
    slug = nombre.lower()
    slug = unicodedata.normalize('NFD', slug)
    slug = ''.join(c for c in slug if unicodedata.category(c) != 'Mn')
    
    # Reemplazar espacios y caracteres especiales con guiones
    slug = re.sub(r'[^a-z0-9]+', '-', slug)
    
    # Limpiar guiones múltiples y de los extremos
    slug = re.sub(r'-+', '-', slug)
    slug = slug.strip('-')
    
    return slug

def validarMotivoRechazo(motivo):
    """
    Valida el motivo de rechazo de una reseña
    - motivo: string con el motivo de rechazo
    """
    errors = []
    
    if not motivo or not motivo.strip():
        errors.append("Debe proporcionar un motivo de rechazo.")
    else:
        motivo_limpio = motivo.strip()
        if len(motivo_limpio) > 200:
            errors.append("El motivo de rechazo no puede exceder los 200 caracteres.")
        elif len(motivo_limpio) < 3:
            errors.append("El motivo de rechazo debe tener al menos 3 caracteres.")
    
    return errors