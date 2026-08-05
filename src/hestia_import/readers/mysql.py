from pathlib import Path
import re

from hestia_import.backup_archive import BackupArchive
from hestia_import.models import Database


class MySQLReader:

    def __init__(self, archive: BackupArchive, root_dir: str):
        self.archive = archive
        self.root_dir = root_dir

    def read(self) -> list[Database]:

        #
        # Método preferido:
        # mysql/*.sql
        #
        databases = self._read_mysql_directory()

        if databases:
            return databases

        #
        # Compatibilidad:
        # mysql.sql
        #
        return self._read_mysql_sql()

    # ---------------------------------------------------------

    def _read_mysql_directory(self) -> list[Database]:

        path = f"{self.root_dir}/mysql"

        result = {}

        for member in self.archive.walk(path):

            if not member.isfile():
                continue

            if not member.name.endswith(".sql"):
                continue

            name = Path(member.name).stem

            result[name] = Database(name=name)

        return sorted(
            result.values(),
            key=lambda db: db.name,
        )

    # ---------------------------------------------------------

    def _read_mysql_sql(self) -> list[Database]:

        path = f"{self.root_dir}/mysql.sql"

        text = self.archive.read_text(path)

        if not text:
            return []

        databases = {}

        #
        # CREATE DATABASE
        #
        for match in re.finditer(
            r"CREATE DATABASE.*?`([^`]+)`",
            text,
            re.IGNORECASE,
        ):

            name = match.group(1)

            databases[name] = Database(name=name)

        #
        # GRANT ALL PRIVILEGES
        #
        for match in re.finditer(
            r"GRANT\s+ALL\s+PRIVILEGES\s+ON\s+`([^`]+)`\.\*\s+TO\s+'([^']+)'",
            text,
            re.IGNORECASE,
        ):

            db_name = match.group(1).replace("\\_", "_")
            user = match.group(2)

            if db_name not in databases:
                databases[db_name] = Database(name=db_name)

            if user not in databases[db_name].users:
                databases[db_name].users.append(user)

        return sorted(...)
