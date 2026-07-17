from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from hestia_import.services.backup import BackupService


class MaildirRestorer:
    """
    Restaura el Maildir de una cuenta de correo desde el backup.
    """

    def restore(
        self,
        backup: BackupService,
        source: str,
        destination: str,
    ) -> None:

        backup.extract_tree(
            source=source,
            destination=destination,
        )
