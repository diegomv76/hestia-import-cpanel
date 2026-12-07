# Hestia Import cPanel

**Migrador de backups de cPanel a HestiaCP**

Herramienta desarrollada en Python para automatizar la migración de cuentas de hosting desde servidores cPanel hacia servidores HestiaCP.

El proyecto permite analizar backups de cPanel, generar un plan de migración y ejecutar las tareas necesarias para restaurar los principales componentes de una cuenta de hosting.

## Características

- Análisis de backups de cPanel.
- Identificación de usuarios y dominios.
- Creación de usuarios en HestiaCP.
- Creación de dominios web.
- Restauración de archivos de sitios web.
- Creación de dominios de correo.
- Creación de cuentas de email.
- Restauración de contraseñas de correo.
- Restauración de contenido Maildir.
- Creación de bases de datos MySQL.
- Restauración de bases de datos desde los dumps del backup.
- Creación de zonas DNS.
- Configuración de registros DNS y DKIM mediante HestiaCP.
- Modo Dry Run para visualizar las operaciones antes de ejecutarlas.

## Requisitos

### Servidor de destino

- Ubuntu o Debian.
- HestiaCP instalado y funcionando.
- Python 3.12 o superior.
- MySQL/MariaDB y cliente de línea de comandos para importar bases de datos.
- Acceso a los comandos administrativos de HestiaCP.
- Permisos suficientes para crear usuarios, dominios, cuentas de correo y bases de datos.

### Backup de origen

El migrador trabaja con backups de cPanel en formato:

```text
cpmove-USUARIO.tar.gz
```

Se recomienda copiar el backup al servidor de destino antes de iniciar la migración.

## Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/diegomv76/hestia-import-cpanel.git
```

Ingresar al directorio:

```bash
cd hestia-import-cpanel
```

### 2. Instalar dependencias del sistema

En Ubuntu/Debian:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git
```

### 3. Crear el entorno virtual

```bash
python3 -m venv .venv
```

### 4. Activar el entorno virtual

```bash
source .venv/bin/activate
```

### 5. Instalar el importador

```bash
pip install --upgrade pip
pip install -e .
```

### 6. Verificar la instalación

```bash
hestia-import --help
```

## Uso

El importador dispone de dos modalidades de ejecución.

### 1. Dry Run (simulación)

Antes de realizar una migración, se recomienda ejecutar el importador sin la opción `--execute`.

```bash
hestia-import execute /ruta/al/cpmove-USUARIO.tar.gz
```

Este modo permite visualizar las operaciones que se realizarían en HestiaCP sin ejecutar los cambios.

Por ejemplo:

```text
Dry Run

[1/7] Crear usuario
[2/7] Crear dominio web
[3/7] Crear zona DNS
[4/7] Crear dominio de correo
[5/7] Crear cuentas de correo
[6/7] Crear bases de datos
[7/7] Restaurar archivos y datos
```

El detalle de las tareas puede variar según el contenido del backup.

### 2. Ejecutar la migración

Una vez revisado el resultado del Dry Run, ejecutar:

```bash
hestia-import execute /ruta/al/cpmove-USUARIO.tar.gz --execute
```

Esta opción realiza las operaciones reales sobre el servidor HestiaCP.

**Importante:** antes de ejecutar una migración, verificar el usuario, los dominios y los recursos existentes en el servidor de destino.

## Ejemplo práctico

Suponiendo que el backup está ubicado en `/home/ubuntu`:

Primero realizar la simulación:

```bash
hestia-import execute /home/ubuntu/cpmove-usuario.tar.gz
```

Si las operaciones previstas son correctas, ejecutar:

```bash
hestia-import execute /home/ubuntu/cpmove-usuario.tar.gz --execute
```

## Restauración de bases de datos

El importador obtiene la información de las bases de datos y sus usuarios desde el backup de cPanel.

Durante la migración:

- Se generan las credenciales necesarias cuando corresponde.
- Se crean las bases de datos en HestiaCP.
- Se importan los dumps SQL.
- Se respetan los nombres de bases de datos y usuarios según las convenciones de HestiaCP.

## Restauración de correo

El importador contempla:

- Creación del dominio de correo.
- Creación de cuentas de email.
- Restauración de contraseñas.
- Restauración del contenido Maildir.

La extracción del backup se realiza mediante un servicio compartido para evitar abrir y procesar repetidamente el archivo comprimido durante la restauración de las distintas cuentas.

## Configuración DNS y DKIM

La creación de las zonas DNS se realiza utilizando los comandos administrativos de HestiaCP.

La IP utilizada para crear la zona se obtiene de las IP registradas en el servidor HestiaCP.

Cuando HestiaCP tiene habilitada la generación DKIM para el dominio de correo, puede generar el registro correspondiente en la zona DNS.

**Importante:** si se utilizan servidores DNS externos, será necesario verificar y sincronizar los registros en el proveedor DNS correspondiente. La creación de la zona local no modifica automáticamente la delegación del dominio.

## Recomendaciones antes de migrar

1. Realizar un backup completo del servidor de origen.
2. Verificar que el backup de cPanel esté íntegro.
3. Comprobar que HestiaCP esté correctamente instalado.
4. Verificar la disponibilidad de espacio en disco.
5. Revisar el resultado del Dry Run.
6. Comprobar que no existan conflictos con usuarios o dominios existentes.
7. Verificar las zonas DNS y los registros de correo después de la migración.
8. Realizar pruebas de funcionamiento de los sitios y cuentas de correo.

## Desarrollo

El proyecto está desarrollado en Python y utiliza una arquitectura modular para separar:

- Lectura y análisis de backups.
- Modelos de datos.
- Planificación de tareas.
- Ejecución de comandos de HestiaCP.
- Restauración de sitios web.
- Restauración de correo.
- Restauración de bases de datos.

## Estado del proyecto

Proyecto en desarrollo.

Las funcionalidades disponibles pueden evolucionar a medida que se incorporen nuevas tareas y mejoras al proceso de migración.

## Repositorio

GitHub:

https://github.com/diegomv76/hestia-import-cpanel

## Licencia

Pendiente de definir.
