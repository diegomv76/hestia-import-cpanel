import os
import shutil
from pathlib import Path

from rich.console import Console

from hestia_import.tasks.mysql import MySQLTasks
from hestia_import.executor.runner import CommandRunner
from hestia_import.hestia.client import HestiaClient
from hestia_import.hestia.inspector import HestiaInspector
from hestia_import.models import (
    MigrationContext,
    MigrationTask,
)
from hestia_import.services.backup import BackupService
from hestia_import.tasks.mail import MailTasks
from hestia_import.tasks.dns import DNSTasks

console = Console()


class HestiaExecutor:
    """
    Convierte una MigrationTask en una acción.
    """

    def __init__(
        self,
        context: MigrationContext,
        dry_run: bool = True,
        backup: BackupService | None = None,
    ):

        self.context = context
        self.backup = backup

        self.client = HestiaClient()

        self.inspector = HestiaInspector()

        self.runner = CommandRunner(
            dry_run=dry_run,
        )

        self.mail = MailTasks(
            context=self.context,
            client=self.client,
            runner=self.runner,
            backup=self.backup,
        )

        self.dns = DNSTasks(
            context=self.context,
            client=self.client,
            runner=self.runner,
        )

        self.mysql = MySQLTasks(
            context=self.context,
            client=self.client,
            runner=self.runner,
            backup=self.backup,
        )

        self.handlers = {
            "create_user": self.create_user,
            "create_domain": self.create_domain,
            "create_dns_domain": self.dns.create_dns_domain,
            "create_mail_domain": self.mail.create_mail_domain,
            "create_alias": self.create_alias,
            "create_mail_account": self.mail.create_mail_account,
            "restore_mail_password": self.mail.restore_mail_password,
            "restore_maildir": self.mail.restore_maildir,
            "create_database": self.mysql.create_database,
            "restore_database": self.mysql.restore_database,
            "restore_web": self.restore_web,
            "install_ssl": self.install_ssl,
        }

    # ---------------------------------------------------------
    # Ejecutar tarea
    # ---------------------------------------------------------

    def execute(
        self,
        task: MigrationTask,
        plan,
    ) -> None:

        #
        # Evitar recrear recursos existentes
        #
        if task.action == "create_user":

            if self.inspector.user_exists(
                task.data["username"]
            ):

                console.print(
                    f"[yellow]⏭ Usuario "
                    f"'{task.data['username']}' ya existe.[/yellow]"
                )
                return

        elif task.action == "create_domain":

            if self.inspector.web_domain_exists(
                task.data["user"],
                task.data["domain"],
            ):

                console.print(
                    f"[yellow]⏭ Dominio "
                    f"'{task.data['domain']}' ya existe.[/yellow]"
                )
                return

        elif task.action == "create_dns_domain":

            if self.inspector.dns_domain_exists(
                task.data["user"],
                task.data["domain"],
        ):

                console.print(
                    f"[yellow]⏭ Zona DNS "
                    f"'{task.data['domain']}' ya existe.[/yellow]"
                )
                return

        elif task.action == "create_mail_domain":

            if self.inspector.mail_domain_exists(
                task.data["user"],
                task.data["domain"],
            ):

                console.print(
                    f"[yellow]⏭ Dominio de correo "
                    f"'{task.data['domain']}' ya existe.[/yellow]"
                )
                return

        elif task.action == "create_mail_account":

            if self.inspector.mail_account_exists(
                task.data["user"],
                task.data["domain"],
                task.data["username"],
            ):

                console.print(
                    f"[yellow]⏭ Cuenta de correo "
                    f"'{task.data['username']}@{task.data['domain']}' "
                    f"ya existe.[/yellow]"
                )

        elif task.action == "create_database":

            database = task.data["database"]

            if self.inspector.database_exists(
                task.data["user"],
                database.hestia_name,
            ):

                console.print(
                    f"[yellow]⏭ Base de datos "
                    f"'{database.name}' ya existe.[/yellow]"
                )
                return

        #
        # Buscar handler
        #
        handler = self.handlers.get(
            task.action
        )

        if handler is None:
            raise ValueError(
                f"Acción no soportada: {task.action}"
            )

        #
        # Ejecutar handler
        #
        result = handler(
            task.data,
            plan,
        )

        if result is None:
            return

        self.runner.run(result)

    # ---------------------------------------------------------
    # Usuario
    # ---------------------------------------------------------

    def create_user(
        self,
        data: dict,
        _plan,
    ):

        return self.client.add_user(
            username=data["username"],
            password=self.context.user_password or "<PASSWORD>",
            email=self.context.admin_email,
            package=self.context.package,
            language=self.context.language,
        )

    # ---------------------------------------------------------
    # Dominio Web
    # ---------------------------------------------------------

    def create_domain(
        self,
        data: dict,
        _plan,
    ):

        return self.client.add_domain(
            user=data["user"],
            domain=data["domain"],
        )

    # ---------------------------------------------------------
    # Alias
    # ---------------------------------------------------------

    def create_alias(
        self,
        data: dict,
        _plan,
    ):

        return self.client.add_alias(
            user=data["user"],
            domain=data["domain"],
            alias=data["alias"],
        )


    # ---------------------------------------------------------
    # Restaurar Web
    # ---------------------------------------------------------

    def restore_web(
        self,
        data: dict,
        _plan,
    ):

        user = data["user"]
        domain = data["domain"]
        source = data["source"]

        destination = (
            Path("/home")
            / user
            / "web"
            / domain
            / "public_html"
        )

        #
        # Dry-run
        #
        if self.runner.dry_run:

            return [
                "#",
                "restore_web",
                source,
                str(destination),
            ]

        #
        # En ejecución real debe existir el BackupService
        # preparado por commands/execute.py
        #
        if self.backup is None:
            raise RuntimeError(
                "BackupService no está disponible."
            )

        #
        # Convertir la ruta guardada por el planner:
        #
        # cpmove-reprearg/homedir/public_html
        #
        # en una ruta relativa al root temporal:
        #
        # homedir/public_html
        #
        source_relative = self._relative_backup_path(
            source
        )

        #
        # Verificar origen
        #
        if not self.backup.exists(
            source_relative
        ):
            raise FileNotFoundError(
                f"No se encontró el directorio web "
                f"en el backup temporal: {source_relative}"
            )

        #
        # Restaurar public_html desde el backup temporal
        #
        self.backup.extract_tree(
            source=source_relative,
            destination=destination,
        )

        #
        # Corregir propietario
        #
        for root, dirs, files in os.walk(
            destination
        ):

            shutil.chown(
                root,
                user=user,
                group=user,
            )

            for name in dirs:

                shutil.chown(
                    Path(root) / name,
                    user=user,
                    group=user,
                )

            for name in files:

                shutil.chown(
                    Path(root) / name,
                    user=user,
                    group=user,
                )

        console.print(
            f"[green]✔[/green] "
            f"Sitio web restaurado en {destination}"
        )

        return None

    # ---------------------------------------------------------
    # Convertir ruta del TAR a ruta relativa del temporal
    # ---------------------------------------------------------

    def _relative_backup_path(
        self,
        source: str,
    ) -> str:

        path = Path(source)

        parts = path.parts

        if len(parts) <= 1:
            return source

        return str(
            Path(*parts[1:])
        )

    # ---------------------------------------------------------
    # SSL
    # ---------------------------------------------------------

    def install_ssl(
        self,
        data: dict,
        _plan,
    ):

        return self.client.install_ssl(
            user=data["user"],
            domain=data["domain"],
        )
