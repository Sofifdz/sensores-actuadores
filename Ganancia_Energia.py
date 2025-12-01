class Ganancia_Energia:
    def __init__(self, sensores, Vo):
        self.sensores = sensores
        self.Vo = Vo

    def setVo(self, Vo):
        self.Vo = Vo

    def Calcular_Ganancia_Energia(self, Va):
        ganancia_total = 0

        for i, sensor in enumerate(self.sensores):
            valor_optimo = self.Vo[i]
            valor_actual = Va[i]

            if sensor["tipo"] == "minimizacion":
                ganancia = max(0, valor_optimo - valor_actual)

            else:
                ganancia = max(0, valor_actual - valor_optimo)

            ganancia_total += ganancia * sensor["peso"]

        return ganancia_total
