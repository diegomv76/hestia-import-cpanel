from rich.console import Console

from hestia_import.executor.runner import CommandRunner
from hestia_import.hestia.client import HestiaClient
from hestia_import.models import (
    Database,
    MigrationContext,
)
from hestia_import.mysql.restore import DatabaseRestorer
from hestia_import.services.backup import BackupService

console = Console()


class MySQLTasks:
    """
    Tareas relacionadas con MySQL.
    """

    def __init__(
        self,
        context: MigrationContext,
        client: HestiaClient,
        runner: CommandRunner,
        backup: BackupService,
    ):

        self.context = context
        self.client = client
        self.runner = runner
        self.backup = backup

        self.restorer = DatabaseRestorer()

    # ---------------------------------------------------------
    # Crear base
    # ---------------------------------------------------------

    def create_database(
        self,
        data,
        _plan,
    ):

        return self.client.add_database(
            user=data["user"],
            database=data["database"],
            dbuser=data["dbuser"],
            password=data["password"],
        )

    # ---------------------------------------------------------
    # Restaurar dump
    # ---------------------------------------------------------

    def restore_database(
        self,
        data,
        _plan,
    ):

        if self.runner.dry_run:

            return [
                "#",
                "restore_database",
                data["database"],
            ]

        database = Database(
            name=data["database"],
            dump_path=data["dump_path"],
        )

        self.restorer.restore(
            backup=self.backup,
            database=database,
            db_user=data["dbuser"],
            db_password=data["password"],
        )

        console.print(
            f"[green]✔[/green] Base restaurada: "
            f"{database.name}"
        )

        return None
