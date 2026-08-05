from pathlib import Path

from hestia_import.backup_archive import BackupArchive


class DatabaseDumpInspector:
    """
    Obtiene información física de los dumps MySQL.

    Se encarga de localizar el dump, conocer su tamaño y,
    más adelante, contar tablas.
    """

    def __init__(
        self,
        archive: BackupArchive,
        root_dir: str,
    ):

        self.archive = archive
        self.root_dir = root_dir

    # ---------------------------------------------------------
    # Localizar dump
    # ---------------------------------------------------------

    def locate(
        self,
        database: str,
    ) -> str | None:

        #
        # Formato moderno:
        #
        # mysql/base.sql
        #
        mysql_dump = (
            f"{self.root_dir}/mysql/{database}.sql"
        )

        if self.archive.exists(mysql_dump):
            return mysql_dump

        #
        # Formato clásico:
        #
        # mysql.sql
        #
        mysql_sql = (
            f"{self.root_dir}/mysql.sql"
        )

        if self.archive.exists(mysql_sql):
            return mysql_sql

        return None

    # ---------------------------------------------------------
    # Tamaño del dump
    # ---------------------------------------------------------

    def size(
        self,
        database: str,
    ) -> int:

        dump = self.locate(database)

        if dump is None:
            return 0

        return self.archive.file_size(dump)

    # ---------------------------------------------------------
    # Cantidad de tablas
    # ---------------------------------------------------------

    def tables(
        self,
        database: str,
    ) -> int:

        dump = self.locate(database)

        if dump is None:
            return 0

        text = self.archive.read_text(dump)

        if not text:
            return 0

        #
        # Backup moderno:
        # cada dump contiene una sola base.
        #
        if dump.endswith(f"/{database}.sql"):

            return text.upper().count(
                "CREATE TABLE"
            )

        #
        # Backup antiguo:
        # todavía no implementado.
        #
        # Más adelante analizaremos únicamente
        # el bloque correspondiente a esta base.
        #
        return 0

    # ---------------------------------------------------------
    # Información completa
    # ---------------------------------------------------------

    def inspect(
        self,
        database: str,
    ) -> dict:

        dump = self.locate(database)

        return {
            "dump_path": dump,
            "size_bytes": self.size(database),
            "tables": self.tables(database),
        }
