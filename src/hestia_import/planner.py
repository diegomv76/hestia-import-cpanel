from hestia_import.models import (
    BackupInfo,
    MigrationPlan,
    MigrationTask,
)

from hestia_import.mysql.password_generator import PasswordGenerator

class MigrationPlanner:
    """
    Genera el plan de migración a partir del BackupInfo.
    """

    def create_plan(self, info: BackupInfo) -> MigrationPlan:

        plan = MigrationPlan(
            backup_file=info.path,
        )

        password_generator = PasswordGenerator()

        #
        # Usuario
        #
        plan.tasks.append(
            MigrationTask(
                action="create_user",
                description=f"Crear usuario '{info.username}'",
                data={
                    "username": info.username,
                },
            )
        )

        #
        # Dominio principal
        #
        plan.tasks.append(
            MigrationTask(
                action="create_domain",
                description=f"Crear dominio '{info.main_domain}'",
                data={
                    "user": info.username,
                    "domain": info.main_domain,
                    "ip": info.ip,
                    "php": info.php_version,
                },
            )
        )

        #
        # Zona DNS
        #
        plan.tasks.append(
            MigrationTask(
                action="create_dns_domain",
                description=f"Crear zona DNS '{info.main_domain}'",
                data={
                    "user": info.username,
                    "domain": info.main_domain,
                    "ip": info.ip,
                },
            )
        )

        #
        # Dominio de correo
        #
        plan.tasks.append(
            MigrationTask(
                action="create_mail_domain",
                description=f"Crear dominio de correo '{info.main_domain}'",
                data={
                    "user": info.username,
                    "domain": info.main_domain,
                },
            )
        )

        #
        # Alias
        #
        default_aliases = {
            f"www.{info.main_domain}",
            f"mail.{info.main_domain}",
        }

        for alias in info.aliases:

            #
            # Hestia crea automáticamente algunos alias.
            #
            if alias in default_aliases:
                continue

            plan.tasks.append(
                MigrationTask(
                    action="create_alias",
                    description=f"Agregar alias '{alias}'",
                    data={
                        "user": info.username,
                        "domain": info.main_domain,
                        "alias": alias,
                    },
                )
            )

        #
        # Cuentas de correo
        #
        for account in info.mail_accounts:

            #
            # Crear cuenta
            #
            plan.tasks.append(
                MigrationTask(
                    action="create_mail_account",
                    description=f"Crear cuenta {account.username}@{account.domain}",
                    data={
                        "user": info.username,
                        "username": account.username,
                        "domain": account.domain,
                        "password_hash": account.password_hash,
                        "quota": account.quota,
                        "home": account.home,
                    },
                )
            )

            #
            # Restaurar contraseña
            #
            plan.tasks.append(
                MigrationTask(
                    action="restore_mail_password",
                    description=f"Restaurar contraseña de {account.username}@{account.domain}",
                    data={
                        "user": info.username,
                        "username": account.username,
                        "domain": account.domain,
                        "password_hash": account.password_hash,
                    },
                )
            )

            #
            # Restaurar Maildir
            #
            plan.tasks.append(
                MigrationTask(
                    action="restore_maildir",
                    description=f"Restaurar Maildir de {account.username}@{account.domain}",
                    data={
                        "source": account.maildir_source,
                        "user": info.username,
                        "domain": account.domain,
                        "username": account.username,
                    },
                )
            )

        #
        # Bases MySQL
        #
        for db in info.databases:


            #
            # Calcular nombres en Hestia
            #
            db.hestia_name = (
                f"{info.username}_{db.name}"
            )


            for user in db.users:

                user.hestia_name = (
                    f"{info.username}_{user.name}"
                )

                #
                # Generar contraseña una única vez.
                #
                if not user.password:
                    user.password = password_generator.generate()

            #
            # Crear base de datos
            #
            plan.tasks.append(
                MigrationTask(
                    action="create_database",
                    description=f"Crear base '{db.name}'",
                    data={
                        "user": info.username,
                        "database": db,
                    },
                )
            )

            #
            # Restaurar dump
            #
            plan.tasks.append(
                MigrationTask(
                    action="restore_database",
                    description=f"Restaurar base '{db.name}'",
                    data={
                        "user": info.username,
                        "database": db,
                    },
                )
            )
        #
        # Restaurar sitio
        #
        plan.tasks.append(
            MigrationTask(
                action="restore_web",
                description="Restaurar archivos del sitio web",
                data={
                    "user": info.username,
                    "domain": info.main_domain,
                    "source": f"{info.root_dir}/homedir/public_html",
                },
            )
        )

        #
        # SSL
        #
        if info.ssl_enabled:

            plan.tasks.append(
                MigrationTask(
                    action="install_ssl",
                    description="Instalar certificado SSL",
                    data={
                        "user": info.username,
                        "domain": info.main_domain,
                    },
                )
            )

        return plan
