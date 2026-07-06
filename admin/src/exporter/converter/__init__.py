import datetime
import pandas as pd

""" Módulo que recibe las tuplas y las exporta a un archivo CSV """

class Converter:
    """ Clase que implementa funciones para convertir un DataFrame a CSV """

    def __init__(self):
        pass

    def convert_to_csv(self, df: pd.DataFrame, path: str) -> str:
        full_path = path + "/" + self.generate_file_name()
        # Por defecto el encoding es UTF-8
        df.to_csv(full_path, index=False)
        return full_path

    def generate_file_name(self) -> str:
        """ Genera el nombre del archivo con la fecha y hora actual en formato YYYMMDD_HHMM """
        tiempo_formateado = datetime.datetime.now().strftime("%Y%m%d_%H%M")
        return f"SITIOS_<{tiempo_formateado}>.csv"
