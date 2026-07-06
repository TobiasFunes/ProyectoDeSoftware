import os
from werkzeug.utils import secure_filename
from flask import current_app
from datetime import timedelta
import uuid

ALLOWED_IMAGE_EXTS = {'jpg', 'png', 'webp'}
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB
MAX_IMAGES_PER_SITE = 10



def allowed_file(filename: str, allowed_exts: set = ALLOWED_IMAGE_EXTS) -> bool:
    """Verifica si la extensión de un archivo está en la lista de extensiones permitidas."""
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in allowed_exts


def validate_file_size(file, max_size: int = MAX_IMAGE_SIZE) -> tuple[bool, str | None]:
    """Valida si el tamaño de un archivo excede el máximo permitido."""
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)
    
    if file_size > max_size:
        size_mb = round(file_size / (1024 * 1024), 2)
        max_mb = max_size // (1024 * 1024)
        return False, f"Archivo {file.filename} excede {max_mb} MB ({size_mb} MB)"
    
    return True, None


def save_image_to_minio(file, sitio_id: int, bucket_name: str = None) -> tuple[dict | None, str | None]:
    """Guarda una imagen en MinIO después de validar su extensión y tamaño."""
    if not allowed_file(file.filename):
        ext = file.filename.rsplit(".", 1)[1].lower() if "." in file.filename else "desconocida"
        return None, f"Archivo '{file.filename}': extensión no permitida (.{ext}). Solo se permiten: JPG, JPEG, PNG, WEBP"
    
    is_valid, error = validate_file_size(file)
    if not is_valid:
        return None, error
    
    try:
        client = current_app.storage
        if not bucket_name:
            bucket_name = current_app.config.get("MINIO_BUCKET", "sitios-historicos")
        
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        object_name = f"sitios/{sitio_id}/{uuid.uuid4()}_{secure_filename(file.filename)}"
        
        client.put_object(
            bucket_name=bucket_name,
            object_name=object_name,
            data=file,
            length=file_size,
            content_type=file.content_type
        )
        
        metadata = {
            'nombre_archivo': file.filename,
            'url': object_name,
            'descripcion': ''
        }
        return metadata, None
        
    except Exception as e:
        return None, f"Error al subir {file.filename}: {str(e)}"


def process_images_for_minio(files, sitio_id: int, existing_count: int = 0) -> tuple[list, list]:
    """Procesa una lista de archivos de imagen, las sube a MinIO y devuelve metadatos o errores."""
    errors = []
    imagenes = []
    
    total_count = existing_count + len([f for f in files if f.filename])
    if total_count > MAX_IMAGES_PER_SITE:
        remaining = MAX_IMAGES_PER_SITE - existing_count
        errors.append(f"Máximo {MAX_IMAGES_PER_SITE} imágenes permitidas (tienes {existing_count}, puedes agregar {remaining})")
        return [], errors
    
    for file in files:
        if not file or not file.filename:
            continue
        
        metadata, error = save_image_to_minio(file, sitio_id)
        if error:
            errors.append(error)
            continue
        
        if metadata:
            imagenes.append(metadata)
    
    return imagenes, errors


def remaining_slots(existing_count: int, max_files: int = MAX_IMAGES_PER_SITE) -> int:
    """Calcula cuántas imágenes más se pueden subir para un sitio."""
    return max(0, max_files - int(existing_count or 0))


def get_sorted_tags(page: int = 1, per_page: int = 100):
    """Obtiene una lista de tags ordenadas alfabéticamente."""
    from src.core.tags.Tags import listar_tags
    result = listar_tags(page=page, per_page=per_page)
    tags = sorted(result.items, key=lambda t: t.nombre.lower())
    return tags


def imagen_url(object_name: str) -> str:
    """Genera la URL presignada de una imagen desde MinIO."""
    if not object_name:
        return None
    
    try:
        client = current_app.storage
        return client.presigned_get_object(
            bucket_name=current_app.config["MINIO_BUCKET"],
            object_name=object_name
        )
    except Exception as e:
        print(f"Error al generar URL presignada para {object_name}: {e}")
        return None


def convert_imagenes_to_presigned(imagenes: list[dict]) -> list[dict]:
    """
    Convierte todas las URLs de una lista de imágenes a URLs presignadas.
    Modifica los diccionarios in-place.
    
    Args:
        imagenes: Lista de diccionarios con datos de imágenes que incluyen 'url'
    
    Returns:
        La misma lista con las URLs convertidas
    """
    for img in imagenes:
        if 'url' in img and img['url']:
            img['url'] = imagen_url(img['url'])
    return imagenes
