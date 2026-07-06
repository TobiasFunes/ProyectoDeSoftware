from marshmallow import Schema, fields, validate

class SitioSchema(Schema):
    nombre_sitio = fields.Str()
    descripcion_breve = fields.Str()
    lat = fields.Float()
    lon = fields.Float()

sitio_schema = SitioSchema(many=True)