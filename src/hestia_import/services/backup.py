from pathlib import Path
import shutil
import tarfile
import tempfile


class BackupService:
    """
    Servicio encargado de preparar y acceder al backup.

    El backup se extrae una sola vez a un directorio temporal.
    Las tareas posteriores trabajan directamente sobre los
    archivos extraídos, evitando recorrer repetidamente el TAR.GZ.
    """

    def __init__(self, backup_file: str | Path):

        self.backup_file = Path(backup_file)

        self.temp_dir: Path | None = None

        self.root_dir: Path | None = None

    # ---------------------------------------------------------
    # Preparar backup
    # ---------------------------------------------------------

    def prepare(self) -> None:
        """
        Extrae el backup completo a un directorio temporal.

        Los symlinks absolutos del servidor de origen se omiten.

        Los symlinks relativos seguros y los hardlinks internos
        se conservan, ya que cPanel puede utilizarlos dentro de
        los Maildir y otros datos del backup.
        """

        if self.temp_dir is not None:
            return

        if not self.backup_file.exists():
            raise FileNotFoundError(
                f"No existe el backup: {self.backup_file}"
            )

        self.temp_dir = Path(
            tempfile.mkdtemp(
                prefix="hestia-import-"
            )
        )

        print(
            f"Extrayendo backup en {self.temp_dir}..."
        )

        # -----------------------------------------------------
        # Filtro seguro para la extracción
        # -----------------------------------------------------

        def safe_filter(
            member: tarfile.TarInfo,
            destination: str,
        ):
            """
            Filtro para backups cPanel.

            - Omite symlinks absolutos.
            - Permite symlinks relativos seguros.
            - Permite hardlinks internos al backup.
            - Aplica data_filter al resto.
            """

            #
            # Symlink
            #
            if member.issym():

                linkname = member.linkname

                #
                # Los enlaces absolutos pertenecen normalmente
                # al servidor cPanel de origen.
                #
                # Ejemplo:
                #
                # access-logs -> /usr/local/apache/domlogs/...
                #
                if Path(linkname).is_absolute():

                    print(
                        f"Omitiendo symlink absoluto: "
                        f"{member.name} -> {linkname}"
                    )

                    return None

                #
                # Symlink relativo.
                #
                # data_filter comprobará que el enlace sea seguro
                # y no escape del directorio temporal.
                #
                return tarfile.data_filter(
                    member,
                    destination,
                )

            #
            # Hardlink
            #
            if member.islnk():

                #
                # IMPORTANTE:
                #
                # cPanel puede utilizar hardlinks entre mensajes
                # de los Maildir.
                #
                # No debemos descartarlos porque podríamos perder
                # mensajes durante la restauración.
                #
                return tarfile.data_filter(
                    member,
                    destination,
                )

            #
            # Archivos y directorios normales
            #
            return tarfile.data_filter(
                member,
                destination,
            )

        # -----------------------------------------------------
        # Extraer TAR.GZ
        # -----------------------------------------------------

        try:

            with tarfile.open(
                self.backup_file,
                "r:*",
            ) as tar:

                tar.extractall(
                    path=self.temp_dir,
                    filter=safe_filter,
                )

        except Exception:

            #
            # Si la extracción falla, eliminar el temporal
            # incompleto para no dejar residuos en /tmp.
            #
            if (
                self.temp_dir is not None
                and self.temp_dir.exists()
            ):

                shutil.rmtree(
                    self.temp_dir
                )

            self.temp_dir = None
            self.root_dir = None

            raise

        # -----------------------------------------------------
        # Detectar directorio raíz del backup
        # -----------------------------------------------------

        #
        # El backup cPanel normalmente contiene un único
        # directorio raíz:
        #
        # cpmove-usuario/
        #
        directories = [
            path
            for path in self.temp_dir.iterdir()
            if path.is_dir()
        ]

        if len(directories) != 1:

            self.cleanup()

            raise RuntimeError(
                "No se pudo determinar el directorio raíz "
                "del backup cPanel."
            )

        self.root_dir = directories[0]

        print(
            f"Backup preparado: {self.root_dir}"
        )

    # ---------------------------------------------------------
    # Obtener ruta dentro del backup
    # ---------------------------------------------------------

    def path(
        self,
        relative_path: str,
    ) -> Path:

        if self.root_dir is None:
            raise RuntimeError(
                "El backup todavía no fue preparado."
            )

        path = Path(
            relative_path.lstrip("/")
        )

        #
        # Si la ruta ya contiene el directorio raíz
        # (ej: cpmove-usuario/mysql/db.sql),
        # eliminarlo para evitar duplicarlo.
        #
        if path.parts:

            if path.parts[0] == self.root_dir.name:

                path = Path(*path.parts[1:])

        return self.root_dir / path

    # ---------------------------------------------------------
    # Verificar existencia
    # ---------------------------------------------------------

    def exists(
        self,
        relative_path: str,
    ) -> bool:

        return self.path(
            relative_path
        ).exists()

    # ---------------------------------------------------------
    # Copiar archivo
    # ---------------------------------------------------------

    def extract_file(
        self,
        source: str,
        destination: str | Path,
    ) -> None:

        source_path = self.path(source)

        destination_path = Path(destination)

        if not source_path.exists():
            raise FileNotFoundError(
                source_path
            )

        destination_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        shutil.copy2(
            source_path,
            destination_path,
        )

    # ---------------------------------------------------------
    # Copiar árbol
    # ---------------------------------------------------------

    def extract_tree(
        self,
        source: str,
        destination: str | Path,
    ) -> None:

        source_path = self.path(source)

        destination_path = Path(destination)

        if not source_path.exists():
            raise FileNotFoundError(
                source_path
            )

        if not source_path.is_dir():
            raise NotADirectoryError(
                source_path
            )

        destination_path.mkdir(
            parents=True,
            exist_ok=True,
        )

        shutil.copytree(
            source_path,
            destination_path,
            dirs_exist_ok=True,
            symlinks=True,
        )

    # ---------------------------------------------------------
    # Limpiar temporal
    # ---------------------------------------------------------

    def cleanup(self) -> None:

        if self.temp_dir is None:
            return

        if self.temp_dir.exists():

            shutil.rmtree(
                self.temp_dir
            )

        self.temp_dir = None
        self.root_dir = None
