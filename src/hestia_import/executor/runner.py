import subprocess

from rich.console import Console

console = Console()


class CommandRunner:
    """
    Ejecuta comandos del sistema.

    dry_run=True:
        Solo imprime.

    dry_run=False:
        Ejecuta realmente.
    """

    def __init__(self, dry_run: bool = True):
        self.dry_run = dry_run

    # ---------------------------------------------------------
    # Ocultar datos sensibles
    # ---------------------------------------------------------

    def _mask_command(
        self,
        command: list[str],
    ) -> list[str]:
        """
        Oculta contraseñas en los comandos mostrados
        por pantalla.
        """

        cmd = command.copy()

        #
        # v-add-user USER PASS EMAIL PACKAGE LANG
        #
        if cmd and cmd[0] == "v-add-user":

            if len(cmd) >= 3:
                cmd[2] = "********"

        #
        # v-add-mail-account USER DOMAIN ACCOUNT PASS
        #
        elif cmd and cmd[0] == "v-add-mail-account":

            if len(cmd) >= 5:
                cmd[4] = "********"

        #
        # v-add-database USER DB USER PASS
        #
        elif cmd and cmd[0] == "v-add-database":

            if len(cmd) >= 5:
                cmd[4] = "********"

        return cmd

    # ---------------------------------------------------------
    # Ejecutar comando
    # ---------------------------------------------------------

    def run(
        self,
        command: list[str],
        capture_output: bool = False,
    ) -> subprocess.CompletedProcess | None:
        """
        Ejecuta un comando.

        Si capture_output=True devuelve stdout y stderr.
        """

        display_command = self._mask_command(command)

        #
        # Dry Run
        #
        if self.dry_run:

            console.print(
                "[cyan]$[/cyan] " + " ".join(display_command)
            )
            return None

        #
        # Mostrar comando
        #
        console.print(
            "[green]►[/green] " + " ".join(display_command)
        )

        try:

            result = subprocess.run(
                command,
                check=True,
                text=True,
                capture_output=capture_output,
            )

        except subprocess.CalledProcessError as e:

            console.print("[red]✖ ERROR[/red]")

            if e.stderr:
                console.print(e.stderr.strip())

            raise

        console.print("[green]✔ OK[/green]")

        return result
