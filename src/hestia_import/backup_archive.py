import json
import tarfile

import yaml


class BackupArchive:
    """
    Capa de acceso a un backup de cPanel.

    Centraliza todas las operaciones sobre el TAR para que el resto
    de la aplicación nunca utilice tarfile directamente.
    """

    def __init__(self, tar: tarfile.TarFile):

        self.tar = tar

        #
        # Índice de miembros
        #
        self.members = {
            member.name: member
            for member in tar.getmembers()
        }

    # ---------------------------------------------------------
    # Existencia
    # ---------------------------------------------------------

    def exists(
        self,
        path: str,
    ) -> bool:

        return path in self.members

    # ---------------------------------------------------------
    # Obtener TarInfo
    # ---------------------------------------------------------

    def get_member(
        self,
        path: str,
    ):

        return self.members.get(path)

    # ---------------------------------------------------------
    # Leer bytes
    # ---------------------------------------------------------

    def read_bytes(
        self,
        path: str,
    ):

        member = self.get_member(path)

        if member is None:
            return None

        fp = self.tar.extractfile(member)

        if fp is None:
            return None

        return fp.read()

    # ---------------------------------------------------------
    # Leer texto
    # ---------------------------------------------------------

    def read_text(
        self,
        path: str,
    ):

        data = self.read_bytes(path)

        if data is None:
            return None

        return data.decode(
            "utf-8",
            errors="ignore",
        )

    # ---------------------------------------------------------
    # YAML
    # ---------------------------------------------------------

    def read_yaml(
        self,
        path: str,
    ):

        text = self.read_text(path)

        if text is None:
            return None

        return yaml.safe_load(text)

    # ---------------------------------------------------------
    # JSON
    # ---------------------------------------------------------

    def read_json(
        self,
        path: str,
    ):

        text = self.read_text(path)

        if text is None:
            return None

        return json.loads(text)

    # ---------------------------------------------------------
    # Tamaño de un archivo
    # ---------------------------------------------------------

    def file_size(
        self,
        path: str,
    ) -> int:

        member = self.get_member(path)

        if member is None:
            return 0

        return member.size

    # ---------------------------------------------------------
    # Listar
    # ---------------------------------------------------------

    def listdir(
        self,
        prefix: str,
    ):

        prefix = prefix.rstrip("/") + "/"

        result = []

        for name in self.members:

            if name.startswith(prefix):
                result.append(name)

        return result

    # ---------------------------------------------------------
    # Recorrer
    # ---------------------------------------------------------

    def walk(
        self,
        prefix: str,
    ):

        prefix = prefix.rstrip("/") + "/"

        for member in self.members.values():

            if member.name.startswith(prefix):
                yield member
