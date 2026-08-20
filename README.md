# RSC CompressLab

RSC CompressLab es una aplicación gráfica para Kali Linux orientada a la creación, inspección y extracción de archivos comprimidos.

## Características

- Creación de archivos ZIP.
- Creación de archivos 7Z.
- Creación de archivos RAR.
- Extracción de ZIP, 7Z y RAR.
- Contraseña opcional para archivos comprimidos.
- Detección de contraseña requerida.
- Detección de contraseña incorrecta.
- Verificación de integridad de archivos comprimidos.
- Inspección del contenido antes de extraer.
- Selección de múltiples archivos.
- Compresión de carpetas completas.
- Detección automática del formato al extraer.
- Interfaz gráfica nativa mediante PySide6 / Qt.
- Integración con el menú de aplicaciones de Kali Linux.

## Versión

0.1.0

## Formatos soportados

- ZIP
- 7Z
- RAR

## Dependencias principales

RSC CompressLab utiliza herramientas disponibles en Kali Linux:

- Python 3
- PySide6 / Qt 6
- zip
- unzip
- 7z
- rar
- unrar

## Ejecución

Durante el desarrollo:

    cd ~/rsc-compresslab
    /usr/bin/python3 -m rsc_compresslab.gui.app

Con el launcher:

    compresslab

## Estructura

    rsc_compresslab/
    ├── assets/
    │   └── rsc-compresslab-logo.png
    ├── core/
    │   └── archive.py
    └── gui/
        └── app.py

## Plataforma

Diseñado actualmente para Kali Linux / Debian AMD64.

## Autor

Eddy Infante M

RSC — Routing • Switching • Cyber
