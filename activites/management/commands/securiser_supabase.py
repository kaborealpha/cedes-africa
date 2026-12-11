from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = ("Active le verrouillage RLS sur toutes les tables du schéma public (Supabase). "
            "Le site, propriétaire des tables, n'est pas concerné ; l'API publique de Supabase n'y a plus accès.")

    def handle(self, *args, **opts):
        if connection.vendor != "postgresql":
            self.stdout.write("Base non PostgreSQL : rien à faire.")
            return
        with connection.cursor() as c:
            c.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND NOT rowsecurity")
            tables = [r[0] for r in c.fetchall()]
            for t in tables:
                c.execute(f'ALTER TABLE public."{t}" ENABLE ROW LEVEL SECURITY')
        self.stdout.write(self.style.SUCCESS(f"RLS activé sur {len(tables)} table(s)."))
