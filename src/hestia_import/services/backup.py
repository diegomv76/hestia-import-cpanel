from pathlib import Path

from hestia_import.archive_extractor import ArchiveExtractor


class BackupService:
    """
    Servicio encargado de acceder al backup.

    Esta clase actúa como fachada sobre ArchiveExtractor para que el resto
    de la aplicación no conozca los detalles del archivo .tar.gz.
    """

    def __init__(self, backup_file: str | Path):

        self.backup_file = Path(backup_file)

    def _extractor(self) -> ArchiveExtractor:

        return ArchiveExtractor(self.backup_file)

    def exists(self, path: str) -> bool:

        return self._extractor().exists(path)

    def extract_file(
        self,
        source: str,
        destination: str | Path,
    ) -> None:

        self._extractor().extract_file(
            source=source,
            destination=destination,
        )

    def extract_tree(
        self,
        source: str,
        destination: str | Path,
    ) -> None:

        self._extractor().extract_tree(
            source=source,
            destination=destination,
        )
