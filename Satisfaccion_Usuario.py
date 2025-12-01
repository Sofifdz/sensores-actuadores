class Satisfaccion_Usuario:
    def __init__(self, sensores, Vo):

        self.sensores = sensores
        self.Vo = Vo

    def setVo(self, Vo):
        self.Vo = Vo

    def Calcular_satisfaccion_usuario(self):

        satisfaccion_total = 0

        for i, sensor in enumerate(self.sensores):
            valor_optimo = self.Vo[i]
            max_val = sensor["max"]
            min_val = sensor["min"]

            if max_val - min_val == 0:
                satisfaccion = 0
            else:
                satisfaccion = 1 - abs(valor_optimo - max_val) / (max_val - min_val)

            satisfaccion_total += satisfaccion * sensor["peso"]

        return satisfaccion_total
