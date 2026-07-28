import typer
from rich.console import Console

from hestia_import.executor.hestia import HestiaExecutor
from hestia_import.models import MigrationContext
from hestia_import.parser import CPanelBackupParser
from hestia_import.planner import MigrationPlanner
from hestia_import.services.backup import BackupService

console = Console()


def execute(
    backup: str,
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Ejecutar realmente las tareas.",
    ),
):
    """
    Mostrar los comandos que se ejecutarían sobre HestiaCP.
    """

    #
    # Analizar backup
    #
    parser = CPanelBackupParser(backup)

    info = parser.analyze()

    #
    # Generar plan de migración
    #
    planner = MigrationPlanner()

    migration = planner.create_plan(info)

    #
    # Contexto de migración
    #
    context = MigrationContext()

    #
    # Preparar BackupService.
    #
    # En dry-run no descomprimimos el backup.
    #
    backup_service = None

    if execute:

        backup_service = BackupService(
            backup
        )

        console.print()
        console.print(
            "[cyan]Preparando backup temporal...[/cyan]"
        )

        backup_service.prepare()

    #
    # Executor
    #
    executor = HestiaExecutor(
        context=context,
        dry_run=not execute,
        backup=backup_service,
    )

    #
    # Mostrar modo de ejecución
    #
    console.rule(
        "[bold green]Dry Run"
        if not execute
        else "[bold red]Ejecución Real"
    )

    #
    # Confirmación para ejecución real
    #
    if execute:

        console.print()
        console.print(
            "[bold red]ATENCIÓN[/bold red]: "
            "Se ejecutarán cambios reales sobre HestiaCP."
        )

        confirm = typer.confirm(
            "¿Desea continuar?",
            default=False,
        )

        if not confirm:
            raise typer.Exit()

    #
    # Ejecutar tareas
    #
    total = len(migration.tasks)

    for index, task in enumerate(
        migration.tasks,
        start=1,
    ):

        console.print()

        console.rule(
            f"[bold blue][{index}/{total}][/bold blue] "
            f"{task.description}"
        )

        executor.execute(
            task,
            migration,
        )
