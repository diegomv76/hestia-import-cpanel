import secrets
import string


class PasswordGenerator:
    """
    Generador de contraseñas seguras.

    Se utiliza para crear las credenciales de los usuarios
    MySQL durante la migración.
    """

    # ---------------------------------------------------------
    # Generar contraseña
    # ---------------------------------------------------------

    def generate(
        self,
        length: int = 24,
        use_symbols: bool = False,
    ) -> str:

        alphabet = (
            string.ascii_letters +
            string.digits
        )

        if use_symbols:
            alphabet += "!@#$%^&*()-_=+"

        while True:

            password = "".join(
                secrets.choice(alphabet)
                for _ in range(length)
            )

            #
            # Requisitos mínimos:
            # - una minúscula
            # - una mayúscula
            # - un número
            #
            if (
                any(c.islower() for c in password)
                and any(c.isupper() for c in password)
                and any(c.isdigit() for c in password)
            ):
                return password
