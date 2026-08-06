from hestia_import.executor.runner import CommandRunner
from hestia_import.hestia.client import HestiaClient
from hestia_import.models import MigrationContext


class DNSTasks:
    """
    Tareas relacionadas con DNS.
    """

    def __init__(
        self,
        context: MigrationContext,
        client: HestiaClient,
        runner: CommandRunner,
    ):

        self.context = context
        self.client = client
        self.runner = runner

    # ---------------------------------------------------------
    # Crear zona DNS
    # ---------------------------------------------------------

    def create_dns_domain(
        self,
        data,
        _plan,
    ):

        return self.client.add_dns_domain(
            user=data["user"],
            domain=data["domain"],
            ip=data["ip"],
        )
