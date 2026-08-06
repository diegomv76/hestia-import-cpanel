from pathlib import Path
import subprocess


class DatabaseImporter:
    """
    Importa un dump SQL dentro de una base de datos MySQL.

    Esta clase no crea bases ni usuarios; únicamente ejecuta
    el cliente mysql para restaurar el contenido del dump.
    """

    def import_dump(
        self,
        dump_file: str | Path,
        database: str,
        user: str,
        password: str,
        host: str = "localhost",
        port: int = 3306,
    ) -> None:

        dump_file = Path(dump_file)

        if not dump_file.exists():
            raise FileNotFoundError(
                f"No existe el dump SQL: {dump_file}"
            )

        command = [
            "mysql",
            f"--host={host}",
            f"--port={port}",
            f"--user={user}",
            f"--password={password}",
            database,
        ]

        with dump_file.open("rb") as fp:


            result = subprocess.run(
                command,
                stdin=fp,
                capture_output=True,
                text=False,
            )

        if result.returncode != 0:

            stderr = (
                result.stderr.decode(
                    errors="ignore"
                )
                if result.stderr
                else ""
            )

            raise RuntimeError(
                f"Error importando '{database}':\n{stderr}"
            )
