from .datos_demo import Command as Base


class Command(Base):
    help = ("Set 2 de datos ficticios (temporada alta con incidencias): más clientes, más reservas por día, más cancelaciones, "
            "más medicación, rechazos y tomas sin comer, y más saldos pendientes. Úselo con --reemplazar para cambiar de set.")

    CLIENTES, MESES, SEMILLA = 120, 12, 7777
    PREFIJO = "8801"
    DEMANDA, PICO_FINDE, PICO_TEMPORADA = 3.4, 2.4, 2.2
    P_CANCELA, P_PAGA_SALDO = 0.16, 0.8
    P_DOS_PERROS, P_MEDICINA, P_SIN_REGISTRO = 0.35, 0.3, 0.1
    PESOS_CONSUMO = [62, 24, 14]
    PESOS_MEDICINA = [82, 12, 6]
