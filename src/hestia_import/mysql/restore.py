from pathlib import Path

from hestia_import.models import Database
from hestia_import.mysql.importer import DatabaseImporter
from hestia_import.services.backup import BackupService


class DatabaseRestorer:
    """
    Orquesta la restauración de una base de datos.

    Localiza el dump SQL dentro del backup preparado y
    delega la importación a DatabaseImporter.
    """

    def __init__(self):

        self.importer = DatabaseImporter()

    # ---------------------------------------------------------
    # Restaurar dump SQL
    # ---------------------------------------------------------

    def restore(
        self,
        backup: BackupService,
        database: Database,
        db_user: str,
        db_password: str,
        host: str = "localhost",
        port: int = 3306,
    ) -> None:

        if not database.dump_path:

            raise RuntimeError(
                f"La base '{database.name}' no posee dump SQL."
            )

        dump_file = backup.path(
            database.dump_path
        )

        if not dump_file.exists():

            raise FileNotFoundError(
                dump_file
            )

        self.importer.import_dump(
            dump_file=dump_file,
            database=database.hestia_name,
            user=db_user,
            password=db_password,
            host=host,
            port=port,
        )
