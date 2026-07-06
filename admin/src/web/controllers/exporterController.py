from flask import Blueprint, request, send_file, make_response, redirect, url_for
from src.exporter.parser import Parser
from src.exporter.converter import Converter
from src.core import board
from src.core.board.sitios import SitioHistorico
from src.core.database import db
from sqlalchemy import select, desc, asc, or_
from src.web.handlers.auth import login_required, check
import os

bp = Blueprint('exporter', __name__)

@bp.route('/exportar', methods=['GET'])
@login_required
@check('export')
def exportar_csv():
    """Exporta los sitios filtrados a un archivo CSV."""
    filtros = {
        'ciudad': request.args.get('ciudad'),
        'provincia': request.args.get('provincia'),
        'estado': request.args.get('estado'),
        'fecha_desde': request.args.get('fecha_desde'),
        'fecha_hasta': request.args.get('fecha_hasta'),
        'visible': request.args.get('visible'),
        'texto': request.args.get('texto'),
        'orden': request.args.get('orden', 'fecha'),
        'direccion': request.args.get('direccion', 'desc'),
        'tags': [int(tid) for tid in request.args.getlist('tags') if tid.isdigit()],
    }
    
    tuplas = []
    resultados: list[SitioHistorico] = board.list_sitios(filtros, paginate=False)
    for res in resultados:
        tuplas.append(res.to_dict())

    # Controlar el caso en el que no se tenga ninguna tupla
    parser = Parser()
    df = parser.parse_result(tuplas)

    converter = Converter()
    file_path = converter.convert_to_csv(df, '/tmp')

    response = make_response(send_file(file_path, as_attachment=True))
    # eliminar el archivo despues de enviarle al usuario
    os.remove(file_path)

    return response