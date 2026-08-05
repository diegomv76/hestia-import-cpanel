from hestia_import.backup_archive import BackupArchive
from hestia_import.models import (
    Database,
    DatabaseUser,
)

from hestia_import.mysql.discover import DatabaseDiscoverer
from hestia_import.mysql.dump import DatabaseDumpInspector
from hestia_import.mysql.grants import DatabaseGrantReader


class MySQLReader:
    """
    Orquesta el análisis de las bases de datos encontradas
    dentro de un backup de cPanel.
    """

    def __init__(
        self,
        archive: BackupArchive,
        root_dir: str,
    ):

        self.archive = archive
        self.root_dir = root_dir

        self.discoverer = DatabaseDiscoverer(
            archive,
            root_dir,
        )

        self.grants = DatabaseGrantReader(
            archive,
            root_dir,
        )

        self.dump = DatabaseDumpInspector(
            archive,
            root_dir,
        )

    # ---------------------------------------------------------
    # Leer bases
    # ---------------------------------------------------------

    def read(self) -> list[Database]:

        databases = []

        #
        # Descubrir nombres
        #
        names = self.discoverer.discover()

        #
        # Usuarios por base
        #
        grants = self.grants.read()

        for name in names:

            info = self.dump.inspect(name)

            #
            # Convertir usuarios en objetos DatabaseUser
            #
            users = [
                DatabaseUser(name=username)
                for username in grants.get(name, [])
            ]

            databases.append(
                Database(
                    name=name,
                    users=users,
                    dump_path=info["dump_path"] or "",
                    size_bytes=info["size_bytes"],
                    tables=info["tables"],
                )
            )

        return sorted(
            databases,
            key=lambda db: db.name,
        )
