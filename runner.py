import mysql.connector
import serial
import time
import random as rnd
from Problema_Satisfaccion import Problema_Satisfaccion as problema, Problema_Satisfaccion

#arduino y sql.
PUERTO_ARDUINO = 'COM7'
BAUD_RATE = 9600
DB_CONFIG = {
    'host': "localhost",
    'user': "root",
    'password': "admin",
    'database': "control_sistema_optimo"
}

ALPHA = 0.7
BETA = 0.3
N_MAX_ITER = 500
TIEMPO_CICLO_SEGS = 30


SENSORES_CONFIG = [
    [28, 16, 5, 0.5, 0],  # ID 1: Temp
    [50, 25, 3, 0.3, 0],  #ID 2: Humedad
    [80, 20, 2, 0.2, 1],  # ID 3: Luz
]


def leer_datos_de_arduino(arduino_serial):

    try:
        start_time = time.time()
        while arduino_serial.in_waiting == 0:
            if time.time() - start_time > arduino_serial.timeout:
                print("Error: Tiempo de espera agotado para la lectura serial.")
                return None
            time.sleep(0.1)

        linea = arduino_serial.readline().decode('utf-8', errors='ignore').strip()

        if "ERR" in linea or not linea:
            print(f"Error o dato vacío recibido de Arduino: {linea}")
            return None

        print(f"LINEA DESDE ARDUINO: {linea}")

        partes = linea.split(',')

        datos = {}
        for p in partes:
            if ":" in p:
                clave, valor = p.split(':')
                datos[clave] = valor

        if not all(k in datos for k in ["T", "H", "L"]):
            print("Error: faltan etiquetas en la lectura.")
            return None

        Va_actual = [
            float(datos["T"]),
            float(datos["H"]),
            float(datos["L"])
        ]

        return Va_actual

    except Exception as e:
        print(f"Error al procesar datos seriales: {e}")
        return None



def guardar_resultados_db(Va, Vo_Final, actuadores, Vo_best):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        sql_sesion = """
            INSERT INTO sesiones_control (satisfaccion_total, alpha, beta)
            VALUES (%s, %s, %s)
        """

        cursor.execute(sql_sesion, (Vo_best, ALPHA, BETA))

        id_sesion_actual = cursor.lastrowid

        for i in range(len(SENSORES_CONFIG)):
            sql_lectura = """
                INSERT INTO lecturas_actuaciones (id_sesion, id_sensor, valor_actual, valor_objetivo, estado_actuador)
                VALUES (%s, %s, %s, %s, %s)
            """
            val = (id_sesion_actual, i + 1, Va[i], Vo_Final[i], actuadores[i])
            cursor.execute(sql_lectura, val)

        conn.commit()
        print(f"-> Datos guardados correctamente en la Sesión ID {id_sesion_actual}.")

    except mysql.connector.Error as err:
        print(f"Error de Base de Datos: {err}")
    except Exception as e:
        print(f"Error general al guardar datos: {e}")
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def ciclo_de_control(arduino):
    print("\n--- INICIANDO CICLO DE CONTROL ---")

    Va = leer_datos_de_arduino(arduino)

    if Va is None:
        print("Ciclo saltado debido a datos no válidos del sensor.")
        return

    print(f"1. Valores Actuales (Va) recibidos: {Va}")

    sensores_dict = []
    for s in SENSORES_CONFIG:
        sensores_dict.append({
            "max": s[0],
            "min": s[1],
            "peso": s[3],
            "tipo": "max" if s[4] == 1 else "min"
        })

    pb = Problema_Satisfaccion(SENSORES_CONFIG, ALPHA, BETA)

    pb.setVa(Va)

    Sol_inicial = [rnd.randrange(SENSORES_CONFIG[i][1], SENSORES_CONFIG[i][0]) for i in range(len(SENSORES_CONFIG))]
    Vo_Inicial = pb.Evaluar_Fo(Sol_inicial)

    Sol_best = Sol_inicial[:]
    Vo_best = Vo_Inicial
    iter_sin_mejoras = 0
    vecino = Sol_best[:]

    while N_MAX_ITER > iter_sin_mejoras:
        mejoro = False

        for sensor in range(len(SENSORES_CONFIG)):
            for op in [1, -1]:
                vecino[sensor] = vecino[sensor] + op
                # Validar rangos
                if (vecino[sensor] > SENSORES_CONFIG[sensor][0] or vecino[sensor] < SENSORES_CONFIG[sensor][1]):
                    vecino[sensor] = vecino[sensor] - op
                    continue

                Vo_vecino = pb.Evaluar_Fo(vecino)

                if Vo_vecino > Vo_best:
                    Vo_best = Vo_vecino
                    Sol_best = vecino[:]
                    iter_sin_mejoras = 0
                    mejoro = True

                vecino[sensor] = vecino[sensor] - op

        if not mejoro:
            iter_sin_mejoras += 1

    Vo_Final = Sol_best
    print(f"2. Valor Óptimo Calculado (Vo): {Vo_Final}. Satisfacción: {Vo_best:.4f}")

    actuadores = []
    for i in range(len(SENSORES_CONFIG)):
        if Va[i] < Vo_Final[i]:
            actuadores.append(1)
        else:
            actuadores.append(0)


    print(f"3. Estado Actuadores a enviar: {actuadores}")

    try:
        mensaje = f"{actuadores[0]},{actuadores[1]},{actuadores[2]}\n"
        arduino.write(mensaje.encode())
        print(f"4. Enviado a Arduino: {mensaje.strip()}")
    except Exception as e:
        print(f"ERROR: Fallo al enviar señal al Arduino: {e}")

    guardar_resultados_db(Va, Vo_Final, actuadores, Vo_best)


if __name__ == "__main__":
    arduino = None
    try:

        print(f"Intentando conectar al puerto {PUERTO_ARDUINO}...")
        arduino = serial.Serial(PUERTO_ARDUINO, BAUD_RATE, timeout=5)
        time.sleep(2)
        print("Conexión con Arduino establecida. Iniciando bucle de control.")

        while True:
            ciclo_de_control(arduino)
            print(f"\n--- Esperando {TIEMPO_CICLO_SEGS} segundos para el próximo ciclo ---")
            time.sleep(TIEMPO_CICLO_SEGS)

    except serial.SerialException as e:
        print(
            f"\n[ERROR CRÍTICO] No se pudo establecer conexión con el puerto {PUERTO_ARDUINO}. Revise que el Arduino esté conectado y el puerto sea correcto.")
        print(f"Detalle del error: {e}")

    finally:
        if arduino and arduino.is_open:
            arduino.close()
            print("Conexión Serial cerrada.")