from pathlib import Path

from rich.console import Console

from hestia_import.executor.runner import CommandRunner
from hestia_import.hestia.client import HestiaClient
from hestia_import.mail.account_restore import MailAccountRestorer
from hestia_import.models import MigrationContext
from hestia_import.services.backup import BackupService

console = Console()


class MailTasks:
    """
    Tareas relacionadas con el correo.
    """

    def __init__(
        self,
        context: MigrationContext,
        client: HestiaClient,
        runner: CommandRunner,
        backup: BackupService | None = None,
    ):

        self.context = context
        self.client = client
        self.runner = runner
        self.backup = backup

        self.mail_restorer = MailAccountRestorer()

    # ---------------------------------------------------------
    # Crear dominio de correo
    # ---------------------------------------------------------

    def create_mail_domain(
        self,
        data,
        _plan,
    ):

        return self.client.add_mail_domain(
            user=data["user"],
            domain=data["domain"],
        )

    # ---------------------------------------------------------
    # Crear cuenta
    # ---------------------------------------------------------

    def create_mail_account(
        self,
        data,
        _plan,
    ):

        return self.client.add_mail_account(
            user=data["user"],
            domain=data["domain"],
            username=data["username"],
            password="<PASSWORD>",
        )

    # ---------------------------------------------------------
    # Restaurar contraseña
    # ---------------------------------------------------------

    def restore_mail_password(
        self,
        data,
        _plan,
    ):

        if self.runner.dry_run:

            return [
                "#",
                "restore_mail_password",
                data["username"],
            ]

        self.mail_restorer.restore_password(
            user=data["user"],
            domain=data["domain"],
            username=data["username"],
            password_hash=data["password_hash"],
        )

        console.print(
            f"[green]✔[/green] Contraseña restaurada para "
            f"{data['username']}@{data['domain']}"
        )

        return None

    # ---------------------------------------------------------
    # Restaurar Maildir
    # ---------------------------------------------------------

    def restore_maildir(
        self,
        data,
        _plan,
    ):

        destination = (
            Path("/home")
            / data["user"]
            / "mail"
            / data["domain"]
            / data["username"]
        )

        #
        # Dry-run
        #
        if self.runner.dry_run:

            return [
                "#",
                "restore_maildir",
                data["source"],
                str(destination),
            ]

        #
        # En ejecución real debe existir el BackupService
        # compartido y preparado previamente.
        #
        if self.backup is None:
            raise RuntimeError(
                "BackupService no está disponible para restaurar el Maildir."
            )

        #
        # Convertir:
        #
        # cpmove-reprearg/homedir/mail/dominio/usuario
        #
        # a:
        #
        # homedir/mail/dominio/usuario
        #
        source_relative = self._relative_backup_path(
            data["source"]
        )

        self.mail_restorer.restore_maildir(
            backup=self.backup,
            source=source_relative,
            user=data["user"],
            domain=data["domain"],
            username=data["username"],
        )

        console.print(
            f"[green]✔[/green] Maildir restaurado para "
            f"{data['username']}@{data['domain']}"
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
