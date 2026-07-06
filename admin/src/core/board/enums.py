import enum

class EstadoConservacionEnum(enum.Enum):
    bueno = "Bueno"
    regular = "Regular"
    malo = "Malo"

class CategoriaSitioEnum(enum.Enum):
    arqueologico = "Arqueológico"
    arquitectura = "Arquitectura"
    infrastructura = "Infraestructura"

class FlagEstado(enum.Enum):
    ON = "ON"
    OFF = "OFF"
    infrastructura = "Infraestructura" 

class ReseñaEstado(enum.Enum):
    Pendiente = "Pendiente"
    Aprobada = "Aprobada"
    Rechazada = "Rechazada"