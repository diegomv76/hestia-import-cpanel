import re

from hestia_import.backup_archive import BackupArchive


class DatabaseGrantReader:
    """
    Obtiene los usuarios con permisos sobre cada base
    leyendo los GRANT del backup.
    """

    def __init__(
        self,
        archive: BackupArchive,
        root_dir: str,
    ):

        self.archive = archive
        self.root_dir = root_dir

    # ---------------------------------------------------------
    # Leer GRANT
    # ---------------------------------------------------------

    def read(self) -> dict[str, list[str]]:

        path = f"{self.root_dir}/mysql.sql"

        text = self.archive.read_text(path)

        if not text:
            return {}

        grants: dict[str, list[str]] = {}

        #
        # Ejemplo:
        #
        # GRANT ALL PRIVILEGES ON `estudior\_wp`.* TO 'estudior_wp'@'localhost';
        #
        pattern = re.compile(
            r"GRANT\s+ALL\s+PRIVILEGES\s+ON\s+`([^`]+)`\.\*\s+TO\s+'([^']+)'",
            re.IGNORECASE,
        )

        for match in pattern.finditer(text):

            database = match.group(1).replace(
                "\\_",
                "_",
            )

            user = match.group(2)

            if database not in grants:
                grants[database] = []

            if user not in grants[database]:
                grants[database].append(user)

        #
        # Ordenar usuarios
        #
        for database in grants:

            grants[database].sort()

        return grants
