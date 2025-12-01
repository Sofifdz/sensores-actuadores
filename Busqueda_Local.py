from Problema_Satisfaccion import Problema_Satisfaccion as problema
import random as rnd


sensores = [
        [28, 16, 5, 0.5, 0],
        [50, 25, 3, 0.3, 0],
        [80, 20, 2, 0.2, 1],
    ]

Vo = [25, 32, 80]
Va = [26, 40, 35]


alpha = 0.7
beta = 0.3

pb = problema(sensores,alpha,beta)
pb.setVa(Va)

#Generar solucion inicial
Sol_inicial = [rnd.randrange(sensores[i][1],sensores[i][0]) for i in range(len(sensores))]
Vo_Inicial = pb.Evaluar_Fo(Sol_inicial)
print("Solucion Inicial:", Sol_inicial)
print("Valor Objetivo Inicial", Vo_Inicial)

Sol_best=Sol_inicial
Vo_best=Vo_Inicial

N_MAX_ITER=500
iter_sin_mejoras=0

vecino=Sol_best
vecino_Vo=0


while(N_MAX_ITER>iter_sin_mejoras):
    local_S=[]
    local_Vo=0

    for sensor in range(len(sensores)):
        for op in [1,-1]:
            vecino[sensor]=vecino[sensor]+op
            if(vecino[sensor]>sensores[sensor][0] or vecino[sensor]<sensores[sensor][1]):
                vecino[sensor] = vecino[sensor] - op

            Vo_vecino=pb.Evaluar_Fo(vecino)
            if Vo_vecino>local_Vo:
                local_S=vecino[:]
                local_Vo=Vo_vecino
            vecino[sensor]=vecino[sensor]-op


    if Vo_best<local_Vo:
        print("Hubo mejora->")
        print("Mejor valor anterior", Vo_best)
        print("Nuevo valor: ", local_Vo)

        Vo_best=local_Vo
        Sol_best=local_S[:]
        iter:iter_sin_mejoras=0
    else:
        iter_sin_mejoras+=1


print(local_S)
print(local_Vo)




