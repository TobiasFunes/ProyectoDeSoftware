from datetime import datetime, timezone, timedelta
import random
from sqlalchemy import func
from src.core import board
from src.core.board.enums import EstadoConservacionEnum, CategoriaSitioEnum, FlagEstado, ReseñaEstado
from src.core.board.flags import AdminFlag
from src.core.models.permisos import *
from src.core.models.usuario import Usuario
from src.core.board.tags import Tags
from src.core.board.enums import EstadoConservacionEnum, CategoriaSitioEnum
from src.core.board import SitioHistorico  # para verificar existencia
from src.core.board.reseñas import Reseñas
from src.core.database import db
from src.core.bcrypt import bcrypt  # Agrega esta importación

def run():
    """Ejecuta todos los seeds para poblar la base de datos con datos iniciales."""

    # Crea sitios adicionales hasta 60 total
    total_actual = db.session.query(SitioHistorico).count()
    objetivo = 60
    estados = list(EstadoConservacionEnum)
    categorias = list(CategoriaSitioEnum)

    # Seed de roles
    seed_permisos()
    seed_roles()

    # Seed de usuarios
    seed_users()
    admin_user_id = 1

    if total_actual < objetivo:
        restantes = objetivo - total_actual
        inicio_idx = total_actual + 1
        for i in range(restantes):
            idx = inicio_idx + i
            nombre = f"Sitio Demo {idx}"
            if db.session.query(SitioHistorico).filter_by(nombre_sitio=nombre).first():
                continue
            estado = estados[idx % len(estados)]
            categoria = categorias[idx % len(categorias)]
            # Variar coordenadas artificialmente dentro de un rango pequeño
            lat = -34.90 + (idx % 50) * 0.01
            lng = -57.95 - (idx % 50) * 0.01
            fecha_registro = datetime.now(timezone.utc) - timedelta(days=idx * 3)
            board.create_sitio( 
                id_user=admin_user_id,
                nombre_sitio=nombre,
                descripcion_breve=f"Descripción breve de {nombre}",
                descripcion_completa=f"Descripción completa y detallada del {nombre} para pruebas de paginación.",
                ciudad=f"Ciudad {idx % 10}",
                provincia=f"Provincia {chr(65 + (idx % 5))}",
                lat=lat,
                lng=lng,
                estado_conservacion=estado,
                anio_inauguracion=1900 + (idx % 120),
                categoria=categoria,
                fecha_de_registro=fecha_registro,
                visible=(idx % 3 != 0),
                tags=[func.random() for _ in range(2)]  # Asigna 2 tags aleatorias
            )

    # Seed de flags administrativas
    seed_flags()
    # Seed de tags
    seed_tags()
    #relaciones
    seed_relaciones_tags(tags_por_sitio=2)
    # Seed de reseñas
    seed_reseñas()


    print(f"✅ Seeds completados - Sitios: {db.session.query(SitioHistorico).count()}, Flags: {db.session.query(AdminFlag).count()}, Tags: {db.session.query(Tags).count()}, Usuarios: {db.session.query(Usuario).count()}, Reseñas: {db.session.query(Reseñas).count()}")

def seed_permisos():
    """ Crear los permisos necesarios para la aplicación """
    permisos = [
        {"nombre": "export", "descripcion": "Exportar datos"},
        {"nombre": "sitio_index", "descripcion": "Ver la lista de sitios"},
        {"nombre": "sitio_show", "descripcion": "Ver detalles de un sitio"},
        {"nombre": "sitio_new", "descripcion": "Ver el formulario para crear un sitio"},
        {"nombre": "sitio_create", "descripcion": "Crear un nuevo sitio"},
        {"nombre": "sitio_edit", "descripcion": "Ver el formulario para editar un sitio"},
        {"nombre": "sitio_update", "descripcion": "Actualizar un sitio existente"},
        {"nombre": "sitio_delete", "descripcion": "Eliminar un sitio"},
        {"nombre": "user_index", "descripcion": "Ver la lista de usuarios"},
        {"nombre": "user_show", "descripcion": "Ver detalles de un usuario"},
        {"nombre": "user_new", "descripcion": "Ver el formulario para crear un usuario"},
        {"nombre": "user_create", "descripcion": "Crear un nuevo usuario"},
        {"nombre": "user_edit", "descripcion": "Ver el formulario para editar un usuario"},
        {"nombre": "user_update", "descripcion": "Actualizar un usuario existente"},
        {"nombre": "user_destroy", "descripcion": "Eliminar un usuario"},
        {"nombre": "historial_view", "descripcion": "Ver el historial de cambios"},
        {"nombre": "flags_edit", "descripcion": "Manejar flags"},
        {"nombre": "tag_create", "descripcion": "Crear nuevos tags"},
        {"nombre": "tag_index", "descripcion": "Ver la gestión de tags"},
        {"nombre": "tag_update", "descripcion": "Actualizar tags"},
        {"nombre": "tag_delete", "descripcion": "Borrar tags"},
        {"nombre": "reseñas_index", "descripcion": "Ver la gestión de reseñas"},
        {"nombre": "reseñas_update", "descripcion": "Actualizar reseñas"},
        {"nombre": "reseñas_delete", "descripcion": "Borrar reseñas"}
    ]

    for permiso in permisos:
        existing_permiso = db.session.query(Permiso).filter_by(nombre=permiso["nombre"]).first()
        if not existing_permiso:
            new_permiso = Permiso(
                nombre=permiso["nombre"],
                descripcion=permiso["descripcion"]
            )
            db.session.add(new_permiso)

    db.session.commit()

def seed_roles():
    """ Crear los roles y vincularlos con sus permisos usando la tabla RolPermiso """
    # 1. Crear los roles si no existen
    roles_data = [
        {"nombre": "ADMIN", "descripcion": "Administrador con todos los permisos"},
        {"nombre": "EDITOR", "descripcion": "Moderador con permisos limitados"},
        {"nombre": "USER", "descripcion": "Usuario estándar con permisos básicos"}
    ]

    for role_data in roles_data:
        existing_role = db.session.query(Rol).filter_by(nombre=role_data["nombre"]).first()
        if not existing_role:
            new_role = Rol(
                nombre=role_data["nombre"],
                descripcion=role_data["descripcion"]
            )
            db.session.add(new_role)
    db.session.commit()

    todos_los_permisos = [p.nombre for p in db.session.query(Permiso.nombre).all()]

    roles_permisos_map = {
        "ADMIN": todos_los_permisos,
        "EDITOR": [
            "sitio_index", "sitio_show", "sitio_new", "sitio_create",
            "sitio_edit", "sitio_update",
            "user_index", "user_show",
            "historial_view", "export",
            "tag_index", "tag_create", "tag_update", "tag_delete",
            "reseñas_index", "reseñas_update", "reseñas_delete"
        ],
        "USER": ["sitio_index", "sitio_show", "user_show"]
    }

    # 3. Crear las vinculaciones en la tabla RolPermiso
    for nombre_rol, lista_permisos in roles_permisos_map.items():
        # Obtener el objeto Rol
        rol = db.session.query(Rol).filter_by(nombre=nombre_rol).one()

        # Obtener los objetos Permiso
        permisos = db.session.query(Permiso).filter(Permiso.nombre.in_(lista_permisos)).all()

        for permiso in permisos:
            # Verificar si la vinculación ya existe para no duplicar
            existing_link = db.session.query(RolPermiso).filter_by(
                rol_id=rol.id,
                permiso_id=permiso.id
            ).first()

            if not existing_link:
                # Crear la vinculación explícitamente
                vinculacion = RolPermiso(rol_id=rol.id, permiso_id=permiso.id)
                db.session.add(vinculacion)

    db.session.commit()

def seed_users():
    """Crea usuarios iniciales si no existen"""
    usuarios_iniciales = [
        {"email": "admin@example.com", "password": "admin123", "nombre": "Admin", "apellido": "Test", "rol_id": "1"},
        {"email": "moderador@example.com", "password": "mod123", "nombre": "Moderador", "apellido": "Test", "rol_id": "2"},
        {"email": "usuario@example.com", "password": "user123", "nombre": "Usuario", "apellido": "Test", "rol_id": "3"},
    ]

    for usuario_data in usuarios_iniciales:
        existing_user = db.session.query(Usuario).filter_by(email=usuario_data["email"]).first()
        if not existing_user:
            # Hashea la contraseña antes de guardar
            hashed_pass = bcrypt.generate_password_hash(usuario_data["password"]).decode('utf-8')
            new_user = Usuario(
                email=usuario_data["email"],
                password=hashed_pass,
                nombre=usuario_data["nombre"],
                apellido=usuario_data["apellido"],
                rol_id=usuario_data["rol_id"]
            )
            
            db.session.add(new_user)

    db.session.commit()

def seed_flags():
    """Crea las flags iniciales del sistema si no existen"""
    flags_iniciales = [
        {
            "nombre": "modo_mantenimiento_admin",
            "descripcion": "Activa el modo mantenimiento para el sitio de administración",
            "estado": FlagEstado.OFF,
            "ultima_modificacion_usuario": "admin"
        },
        {
            "nombre": "modo_mantenimiento_portal",
            "descripcion": "Activa el modo mantenimiento para el portal público",
            "estado": FlagEstado.OFF,
            "ultima_modificacion_usuario": "admin"
        },
        {
            "nombre": "permitir_nuevas_resenas",
            "descripcion": "Permite a los usuarios crear y ver nuevas reseñas",
            "estado": FlagEstado.OFF,
            "ultima_modificacion_usuario": "moderador"
        }
    ]
    
    flags_creadas = 0
    flags_existentes = 0
    
    for flag_data in flags_iniciales:
        # Verificar si la flag ya existe
        existing_flag = db.session.query(AdminFlag).filter_by(nombre=flag_data["nombre"]).first()
        
        if not existing_flag:
            new_flag = AdminFlag(
                nombre=flag_data["nombre"],
                descripcion=flag_data["descripcion"],
                estado=flag_data["estado"],
                ultima_modificacion_usuario=flag_data["ultima_modificacion_usuario"],
                ultima_modificacion_fecha=datetime.now(timezone.utc)
            )
            db.session.add(new_flag)
            flags_creadas += 1
        else:
            flags_existentes += 1
    
    db.session.commit()
    print(f"Flags: {flags_creadas} creadas, {flags_existentes} ya existían. Total: {db.session.query(AdminFlag).count()}")

def seed_tags():
    """Crea las tags iniciales del sistema si no existen"""
    tags_ejemplo = [
        {"nombre": "Historia", "slug": "historia"},
        {"nombre": "Cultura", "slug": "cultura"},
        {"nombre": "Patrimonio", "slug": "patrimonio"},
        {"nombre": "Arquitectura", "slug": "arquitectura"},
        {"nombre": "Turismo", "slug": "turismo"},
        {"nombre": "Religioso", "slug": "religioso"},
        {"nombre": "Colonial", "slug": "colonial"},
        {"nombre": "Indígena", "slug": "indigena"},
        {"nombre": "Museo", "slug": "museo"},
        {"nombre": "Arte", "slug": "arte"},
        {"nombre": "Monumento", "slug": "monumento"},
        {"nombre": "Plaza", "slug": "plaza"},
        {"nombre": "Iglesia", "slug": "iglesia"},
        {"nombre": "Teatro", "slug": "teatro"},
        {"nombre": "Biblioteca", "slug": "biblioteca"},
        {"nombre": "Parque", "slug": "parque"},
        {"nombre": "Cementerio", "slug": "cementerio"},
        {"nombre": "Fortaleza", "slug": "fortaleza"},
        {"nombre": "Castillo", "slug": "castillo"},
        {"nombre": "Ruinas", "slug": "ruinas"},
        {"nombre": "Mercado", "slug": "mercado"},
        {"nombre": "Barrio Histórico", "slug": "barrio-historico"},
        {"nombre": "Edificio Gubernamental", "slug": "edificio-gubernamental"},
        {"nombre": "Casa Histórica", "slug": "casa-historica"},
        {"nombre": "Sitio Arqueológico", "slug": "sitio-arqueologico"},
        {"nombre": "Patrimonio Mundial", "slug": "patrimonio-mundial"}
    ]
    
    tags_creadas = 0
    tags_existentes = 0
    
    for tag_data in tags_ejemplo:
        # Verificar si la tag ya existe
        existing_tag = db.session.query(Tags).filter_by(nombre=tag_data["nombre"]).first()
        
        if not existing_tag:
            new_tag = Tags(
                nombre=tag_data["nombre"],
                slug=tag_data["slug"],
                fecha_creacion=datetime.now(timezone.utc)
            )
            db.session.add(new_tag)
            tags_creadas += 1
        else:
            tags_existentes += 1
    
    db.session.commit()
    print(f"Tags: {tags_creadas} creadas, {tags_existentes} ya existían. Total: {db.session.query(Tags).count()}")

def seed_relaciones_tags(tags_por_sitio: int = 2):
    """Asigna tags aleatorias a los sitios que no tengan tags aún."""
    try:
        tags = db.session.query(Tags).all()
        if not tags:
            print("No hay tags para asociar.")
            return

        sitios = db.session.query(SitioHistorico).all()
        for sitio in sitios:
            # evitar reasignar si ya tiene tags
            if sitio.tags and len(sitio.tags) > 0:
                continue

            # elegir tags aleatorias (sin repetir)
            seleccionadas = random.sample(tags, min(tags_por_sitio, len(tags)))
            sitio.tags = seleccionadas  # usa la relación many-to-many
            db.session.add(sitio)

        db.session.commit()
        print(f"Relaciones tags->sitios creadas/actualizadas para {len(sitios)} sitios.")
    except Exception as e:
        db.session.rollback()
        print(f"Error asignando tags a sitios: {e}")
        raise

def seed_reseñas():
    """Crea reseñas de ejemplo si no existen"""
    # Verificar si ya existen reseñas
    if db.session.query(Reseñas).count() > 0:
        print("Ya existen reseñas en la base de datos.")
        return

    # Obtener sitios y usuarios existentes
    sitios = db.session.query(SitioHistorico).all()
    usuarios = db.session.query(Usuario).all()

    if not sitios:
        print("No hay sitios disponibles para crear reseñas de ejemplo.")
        return
    if not usuarios:
        print("No hay usuarios disponibles para crear reseñas de ejemplo.")
        return

    objetivo = 26
    reseñas_creadas = 0

    for i in range(objetivo):
        usuario = usuarios[i % len(usuarios)]
        sitio = sitios[i % len(sitios)]
        clasificacion = (i % 5) + 1

        contenido = (
            f"Reseña de prueba #{i+1} para {sitio.nombre_sitio}. "
            "Contenido generado automáticamente para pruebas de paginación y filtros. "
            "Ejemplo de texto que ayuda a validar la interfaz de listados."
        )

        # Distribuir estados: mayor parte aprobadas/pendientes, algunas rechazadas
        if i % 10 == 7:
            estado = ReseñaEstado.Rechazada
            motivo_rechazo = "Motivo de prueba: incumple políticas (lenguaje inapropiado)."
        elif i % 3 == 0:
            estado = ReseñaEstado.Aprobada
            motivo_rechazo = None
        else:
            estado = ReseñaEstado.Pendiente
            motivo_rechazo = None

        fecha_creacion = datetime.now(timezone.utc) - timedelta(days=i)

        nueva_reseña = Reseñas(
            usuario_id=usuario.id,
            clasificacion=clasificacion,
            contenido=contenido,
            estado=estado,
            sitio_id=sitio.id,
            fecha_creacion=fecha_creacion,
            motivo_rechazo=motivo_rechazo
        )
        db.session.add(nueva_reseña)
        reseñas_creadas += 1

    db.session.commit()

    # Contar por estado
    pendientes = db.session.query(Reseñas).filter_by(estado=ReseñaEstado.Pendiente).count()
    aprobadas = db.session.query(Reseñas).filter_by(estado=ReseñaEstado.Aprobada).count()
    rechazadas = db.session.query(Reseñas).filter_by(estado=ReseñaEstado.Rechazada).count()

    print(f"Reseñas: {reseñas_creadas} creadas ({pendientes} pendientes, {aprobadas} aprobadas, {rechazadas} rechazadas). Total: {db.session.query(Reseñas).count()}")