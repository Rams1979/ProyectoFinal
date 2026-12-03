"""Vistas del schema «reporte» para Power BI: solo lo que el análisis necesita, sin nombres, teléfonos, correos ni textos libres
(Ley 8968). Se recrean con el comando crear_vistas_reporte; el usuario de Power BI solo lee este schema."""
from decimal import Decimal

from django.conf import settings

ZONA = "America/Costa_Rica"


def vistas():
    recargo = 1 + Decimal(settings.RECARGO_SEGUNDO_PERRO) / 100
    local = lambda col: f"({col} AT TIME ZONE '{ZONA}')"
    return [
        ("dim_habitacion", """
            SELECT id AS habitacion_id, numero, tamano, tarifa_noche, capacidad_perros, activa
            FROM hotel_habitacion"""),
        ("dim_cliente", f"""
            SELECT id AS cliente_id, estado, canal_preferido, como_nos_conocio,
                   {local('creado')}::date AS fecha_registro, descuento_pct
            FROM hotel_cliente"""),
        ("dim_perro", """
            SELECT id AS perro_id, cliente_id, sexo, raza, peso_kg,
                   CASE WHEN peso_kg IS NULL THEN NULL WHEN peso_kg <= 10 THEN 'pequeno' WHEN peso_kg <= 25 THEN 'mediano'
                        WHEN peso_kg <= 45 THEN 'grande' ELSE 'gigante' END AS tamano,
                   esterilizado,
                   CASE WHEN nacimiento IS NULL THEN NULL ELSE EXTRACT(YEAR FROM age(CURRENT_DATE, nacimiento))::int END AS edad_anios
            FROM hotel_perro"""),
        ("dim_fecha", """
            SELECT d::date AS fecha, EXTRACT(YEAR FROM d)::int AS anio, EXTRACT(MONTH FROM d)::int AS mes,
                   to_char(d, 'YYYY-MM') AS anio_mes, EXTRACT(ISODOW FROM d)::int AS dia_semana_num,
                   EXTRACT(ISODOW FROM d) IN (6, 7) AS es_fin_de_semana
            FROM generate_series(
                date_trunc('year', LEAST(COALESCE((SELECT MIN(entrada) FROM hotel_reserva), CURRENT_DATE), CURRENT_DATE)),
                date_trunc('year', CURRENT_DATE) + interval '3 years' - interval '1 day',
                interval '1 day') AS d"""),
        ("fact_reserva", f"""
            SELECT r.id AS reserva_id, r.habitacion_id, r.cliente_id, r.perro_ref_id AS perro_id, r.perro2_ref_id AS perro2_id,
                   r.entrada, r.salida, (r.salida - r.entrada) AS noches,
                   COALESCE(r.tarifa_noche, h.tarifa_noche) AS tarifa_noche,
                   CASE WHEN r.perro2 <> '' THEN 2 WHEN r.perro <> '' THEN 1 ELSE 0 END AS num_perros,
                   ROUND(COALESCE(r.tarifa_noche, h.tarifa_noche) * (r.salida - r.entrada)
                         * CASE WHEN r.perro2 <> '' THEN {recargo} ELSE 1 END, 2) AS total,
                   r.estado, {local('r.creada')}::date AS fecha_creacion,
                   r.entrada - {local('r.creada')}::date AS dias_anticipacion,
                   CASE WHEN r.creada_por_id IS NULL THEN 'cliente' ELSE 'personal' END AS origen,
                   r.principal_id,
                   (r.principal_id IS NOT NULL OR EXISTS (SELECT 1 FROM hotel_reserva a WHERE a.principal_id = r.id)) AS es_grupal,
                   {local('r.checkin_en')} AS checkin_en, {local('r.checkout_en')} AS checkout_en,
                   {local('r.cancelada_en')} AS cancelada_en
            FROM hotel_reserva r JOIN hotel_habitacion h ON h.id = r.habitacion_id"""),
        ("fact_ocupacion_dia", """
            SELECT r.id AS reserva_id, r.habitacion_id, d::date AS fecha, r.estado,
                   CASE WHEN r.perro2 <> '' THEN 2 ELSE 1 END AS perros
            FROM hotel_reserva r
            CROSS JOIN LATERAL generate_series(r.entrada::timestamp, (r.salida - 1)::timestamp, interval '1 day') AS d
            WHERE r.estado <> 'cancelada' AND r.salida > r.entrada"""),
        ("fact_pago", f"""
            SELECT p.id AS pago_id, p.reserva_id, {local('p.creado')}::date AS fecha,
                   EXTRACT(HOUR FROM {local('p.creado')})::int AS hora, p.tipo, p.metodo, p.monto,
                   CASE WHEN p.tipo = 'devolucion' THEN -p.monto ELSE p.monto END AS monto_neto
            FROM hotel_pago p"""),
        ("fact_cuidado", f"""
            SELECT t.id AS tarea_id, i.reserva_id, r.habitacion_id, r.perro_ref_id AS perro_principal_id, t.fecha, i.tipo,
                   i.hora AS hora_plan, t.hecha, {local('t.hecha_en')} AS hecha_en, t.consumo, t.resultado,
                   (t.observaciones <> '') AS con_observacion, (t.porcion_motivo <> '') AS porcion_distinta,
                   CASE WHEN t.hecha AND t.hecha_en IS NOT NULL AND i.hora IS NOT NULL
                        THEN ROUND(EXTRACT(EPOCH FROM ({local('t.hecha_en')}::time - i.hora)) / 60) END AS minutos_de_diferencia
            FROM hotel_tarea t JOIN hotel_itemplan i ON i.id = t.item_id JOIN hotel_reserva r ON r.id = i.reserva_id"""),
    ]
