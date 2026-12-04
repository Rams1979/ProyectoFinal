from .datos_demo import Command as Base


class Command(Base):
    help = ("Set 3 de datos ficticios para mostrar el prototipo: 45 clientes, un mes de historia, hotel bien ocupado hoy, "
            "llegadas de hoy sin check-in, y tomas y medicinas pendientes para ver el cuidado y sus alertas.")

    CLIENTES, MESES, SEMILLA = 45, 1, 314
    PREFIJO = "8802"
    DEMANDA, PICO_FINDE, PICO_TEMPORADA = 6.0, 1.0, 0.0
    P_CANCELA, P_PAGA_SALDO = 0.05, 0.95
    P_DOS_PERROS, P_MEDICINA, P_SIN_REGISTRO = 0.25, 0.3, 0.12
    PESOS_CONSUMO = [72, 18, 10]
    PESOS_MEDICINA = [90, 7, 3]
    LLEGADAS_HOY_SIN_CHECKIN = True
