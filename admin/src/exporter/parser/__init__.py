from src.core.board.sitios import SitioHistorico
import pandas as pd

""" Módulo que recibe tuplas y las convierte en DataFrames de pandas """

class Parser:
    """ Clase que recibe un objeto Result y lo convierte en DataFrame """

    def __init__(self):
        pass

    def parse_result(self, result: list[SitioHistorico]) -> pd.DataFrame:
        """ Convierte un objeto tipo Result en un DataFrame de pandas """
        df = pd.DataFrame(result)
        return df