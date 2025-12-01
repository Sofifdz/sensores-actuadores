from Ganancia_Energia import Ganancia_Energia
from Satisfaccion_Usuario import Satisfaccion_Usuario

class Problema_Satisfaccion:
    def __init__(self, sensores, alpha, beta):

        self.sensores = [
            {
                "max": s[0],
                "min": s[1],
                "costo": s[2],
                "peso": s[3],
                "tipo": "min" if s[4] == 0 else "max"
            }
            for s in sensores
        ]

        self.alpha = alpha
        self.beta = beta

        self.Vo = []
        self.Va = []

        self.energia = Ganancia_Energia(self.sensores, self.Vo)
        self.usuario = Satisfaccion_Usuario(self.sensores, self.Vo)

    def setVa(self, va):
        self.Va = va

    def Evaluar_Fo(self, vo):
        self.Vo = vo
        self.energia.setVo(vo)
        self.usuario.setVo(vo)

        Fo = (self.alpha * self.usuario.Calcular_satisfaccion_usuario()) + \
             (self.beta * self.energia.Calcular_Ganancia_Energia(self.Va))

        return Fo
