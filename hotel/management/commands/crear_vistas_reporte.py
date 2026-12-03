import getpass
import os

from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction

from hotel.vistas_reporte import vistas


class Command(BaseCommand):
    help = ("Crea (o recrea) el schema «reporte» con las vistas para Power BI y, opcionalmente, un usuario de solo lectura que "
            "solo ve ese schema. La clave se toma de POWERBI_PASSWORD o se pide por pantalla; nunca se guarda en el repositorio.")

    def add_arguments(self, p):
        p.add_argument("--usuario", default="powerbi", help="Usuario de solo lectura (por defecto powerbi)")
        p.add_argument("--sin-usuario", action="store_true", help="Solo crear las vistas")

    def handle(self, *args, **o):
        if connection.vendor != "postgresql":
            raise CommandError("Las vistas de reporte requieren PostgreSQL.")
        usuario, clave = o["usuario"], None
        if not o["sin_usuario"]:
            clave = os.environ.get("POWERBI_PASSWORD") or getpass.getpass(f"Clave para el usuario {usuario} (mínimo 12 caracteres): ")
            if len(clave) < 12:
                raise CommandError("La clave debe tener al menos 12 caracteres.")
        with transaction.atomic(), connection.cursor() as c:
            c.execute("CREATE SCHEMA IF NOT EXISTS reporte")
            for nombre, sql in vistas():
                c.execute(f"DROP VIEW IF EXISTS reporte.{nombre} CASCADE")
                c.execute(f"CREATE VIEW reporte.{nombre} AS {sql}")
            self.stdout.write(f"Vistas creadas en el schema reporte: {', '.join(n for n, _ in vistas())}.")
            if clave:
                self._usuario(c, usuario, clave)
        if clave:
            self.stdout.write(f"Usuario de solo lectura «{usuario}» listo; solo ve el schema reporte.")

    def _usuario(self, c, usuario, clave):
        base = connection.settings_dict["NAME"]
        c.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", [usuario])
        verbo = "ALTER ROLE %I LOGIN PASSWORD %L" if c.fetchone() else "CREATE ROLE %I LOGIN PASSWORD %L"
        for plantilla, args in (
            (verbo, [usuario, clave]),
            ("ALTER ROLE %I NOSUPERUSER NOCREATEDB NOCREATEROLE", [usuario]),
            ("GRANT CONNECT ON DATABASE %I TO %I", [base, usuario]),
            ("REVOKE ALL ON SCHEMA public FROM %I", [usuario]),
            ("REVOKE ALL ON ALL TABLES IN SCHEMA public FROM %I", [usuario]),
            ("GRANT USAGE ON SCHEMA reporte TO %I", [usuario]),
            ("GRANT SELECT ON ALL TABLES IN SCHEMA reporte TO %I", [usuario]),
            ("ALTER DEFAULT PRIVILEGES IN SCHEMA reporte GRANT SELECT ON TABLES TO %I", [usuario]),
        ):
            c.execute("SELECT format(%s, " + ", ".join(["%s"] * len(args)) + ")", [plantilla, *args])
            c.execute(c.fetchone()[0])
