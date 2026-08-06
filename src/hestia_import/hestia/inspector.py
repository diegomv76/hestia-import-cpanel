import subprocess


class HestiaInspector:
    """
    Permite consultar el estado actual de HestiaCP.

    No modifica nada.
    Solamente verifica la existencia de recursos.
    """

    # ---------------------------------------------------------
    # Usuario
    # ---------------------------------------------------------

    def user_exists(
        self,
        username: str,
    ) -> bool:

        result = subprocess.run(
            [
                "v-list-user",
                username,
                "json",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        return result.returncode == 0

    # ---------------------------------------------------------
    # Dominio Web
    # ---------------------------------------------------------

    def web_domain_exists(
        self,
        user: str,
        domain: str,
    ) -> bool:

        result = subprocess.run(
            [
                "v-list-web-domain",
                user,
                domain,
                "json",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        return result.returncode == 0

    # ---------------------------------------------------------
    # Dominio Mail
    # ---------------------------------------------------------

    def mail_domain_exists(
        self,
        user: str,
        domain: str,
    ) -> bool:

        result = subprocess.run(
            [
                "v-list-mail-domain",
                user,
                domain,
                "json",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        return result.returncode == 0

    # ---------------------------------------------------------
    # Cuenta Mail
    # ---------------------------------------------------------

    def mail_account_exists(
        self,
        user: str,
        domain: str,
        username: str,
    ) -> bool:

        result = subprocess.run(
            [
                "v-list-mail-account",
                user,
                domain,
                username,
                "json",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        return result.returncode == 0

    # ---------------------------------------------------------
    # Base MySQL
    # ---------------------------------------------------------

    def database_exists(
        self,
        user: str,
        database: str,
    ) -> bool:

        result = subprocess.run(
            [
                "v-list-database",
                user,
                database,
                "json",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        return result.returncode == 0

    # ---------------------------------------------------------
    # Zona DNS
    # ---------------------------------------------------------

    def dns_domain_exists(
        self,
        user: str,
        domain: str,
    ) -> bool:

        result = subprocess.run(
            [
                "v-list-dns-domain",
                user,
                domain,
                "json",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        return result.returncode == 0

    # ---------------------------------------------------------
    # IP principal del servidor
    # ---------------------------------------------------------

    def default_ip(self) -> str:

        result = subprocess.run(
            [
                "v-list-sys-ips",
                "json",
            ],
            capture_output=True,
            text=True,
            check=True,
        )

        import json

        data = json.loads(result.stdout)

        #
        # Devuelve la primera IP compartida encontrada.
        #
        for ip in data.keys():
            return ip

        raise RuntimeError(
            "No se encontró ninguna IP en Hestia."
        )

    # ---------------------------------------------------------
    # IP principal del servidor
    # ---------------------------------------------------------

    def default_ip(
        self,
    ) -> str:

        import json

        result = subprocess.run(
            [
                "v-list-sys-ips",
                "json",
            ],
            capture_output=True,
            text=True,
            check=True,
        )

        data = json.loads(
            result.stdout
        )

        #
        # Primera IP configurada
        #
        for ip in data:

            return ip

        raise RuntimeError(
            "No se encontró ninguna IP configurada en Hestia."
        )
