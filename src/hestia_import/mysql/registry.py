from hestia_import.models import Database


class DatabaseRegistry:
    """
    Registro de las bases de datos procesadas durante
    la migración.
    """

    def __init__(self):

        self._databases: dict[str, Database] = {}

    # ---------------------------------------------------------
    # Registrar base
    # ---------------------------------------------------------

    def register(
        self,
        database: Database,
    ) -> None:

        self._databases[database.name] = database

    # ---------------------------------------------------------
    # Obtener base
    # ---------------------------------------------------------

    def get(
        self,
        name: str,
    ) -> Database | None:

        return self._databases.get(name)

    # ---------------------------------------------------------
    # Existe
    # ---------------------------------------------------------

    def exists(
        self,
        name: str,
    ) -> bool:

        return name in self._databases

    # ---------------------------------------------------------
    # Todas las bases
    # ---------------------------------------------------------

    def all(
        self,
    ) -> list[Database]:

        return list(
            self._databases.values()
        )

    # ---------------------------------------------------------
    # Limpiar
    # ---------------------------------------------------------

    def clear(
        self,
    ) -> None:

        self._databases.clear()
