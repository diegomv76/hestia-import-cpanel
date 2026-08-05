from pathlib import Path
import re

from hestia_import.backup_archive import BackupArchive


class DatabaseDiscoverer:
    """
    Descubre las bases de datos presentes en un backup de cPanel.

    Soporta ambos formatos:

        mysql/
            db1.sql
            db2.sql

    y

        mysql.sql
    """

    def __init__(
        self,
        archive: BackupArchive,
        root_dir: str,
    ):

        self.archive = archive
        self.root_dir = root_dir

    # ---------------------------------------------------------
    # Descubrir bases
    # ---------------------------------------------------------

    def discover(self) -> list[str]:

        databases = self._discover_from_mysql_directory()

        if databases:
            return databases

        return self._discover_from_mysql_sql()

    # ---------------------------------------------------------
    # mysql/*.sql
    # ---------------------------------------------------------

    def _discover_from_mysql_directory(
        self,
    ) -> list[str]:

        prefix = f"{self.root_dir}/mysql"

        result = set()

        for member in self.archive.walk(prefix):

            if not member.isfile():
                continue

            if not member.name.endswith(".sql"):
                continue

            result.add(
                Path(member.name).stem
            )

        return sorted(result)

    # ---------------------------------------------------------
    # mysql.sql
    # ---------------------------------------------------------

    def _discover_from_mysql_sql(
        self,
    ) -> list[str]:

        path = f"{self.root_dir}/mysql.sql"

        text = self.archive.read_text(path)

        if not text:
            return []

        result = set()

        #
        # CREATE DATABASE
        #
        for match in re.finditer(
            r"CREATE DATABASE.*?`([^`]+)`",
            text,
            re.IGNORECASE,
        ):

            result.add(
                match.group(1)
            )

        #
        # GRANT ALL PRIVILEGES
        #
        for match in re.finditer(
            r"GRANT\s+ALL\s+PRIVILEGES\s+ON\s+`([^`]+)`\.\*",
            text,
            re.IGNORECASE,
        ):

            result.add(
                match.group(1).replace(
                    "\\_",
                    "_",
                )
            )

        return sorted(result)
