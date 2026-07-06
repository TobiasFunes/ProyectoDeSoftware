import pandas as pd
import datetime
from src.exporter.converter import Converter

""" Test para el submódulo converter del módulo exporter """

class TestConverter:
    """ TestClass para el submódulo converter """

    def test_generate_file_name(self):
        """ Test para la función que genera un titulo con el tiempo actual"""

        # Puede haber cierto margen de error en este test

        converter = Converter()

        titulo_actual = converter.generate_file_name()

        tiempo_formateado = datetime.datetime.now().strftime("%Y%m%d_%H%M")
        titulo_esperado = f"SITIOS_<{tiempo_formateado}>.csv"

        assert titulo_actual == titulo_esperado
