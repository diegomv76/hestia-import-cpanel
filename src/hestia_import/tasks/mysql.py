from rich.console import Console

from hestia_import.executor.runner import CommandRunner
from hestia_import.hestia.client import HestiaClient
from hestia_import.models import (
    Database,
    DatabaseUser,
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

        database: Database = data["database"]

        if not database.users:
            raise RuntimeError(
                f"La base '{database.name}' no posee usuarios."
            )

        #
        # Por ahora utilizamos el primer usuario.
        #
        user: DatabaseUser = database.users[0]


        return self.client.add_database(
            user=data["user"],
            database=database.name,
            dbuser=user.name,
            password=user.password,
        )

    # ---------------------------------------------------------
    # Restaurar dump
    # ---------------------------------------------------------

    def restore_database(
        self,
        data,
        _plan,
    ):

        database: Database = data["database"]

        if not database.users:
            raise RuntimeError(
                f"La base '{database.name}' no posee usuarios."
            )

        user: DatabaseUser = database.users[0]

        if self.runner.dry_run:

            return [
                "#",
                "restore_database",
                database.hestia_name,
            ]


        self.restorer.restore(
            backup=self.backup,
            database=database,
            db_user=user.hestia_name,
            db_password=user.password,
        )

        console.print(
            f"[green]✔[/green] Base restaurada: "
            f"{database.hestia_name}"
        )

        return None
