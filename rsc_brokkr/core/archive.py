from __future__ import annotations

import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


SUPPORTED_FORMATS = {
    "zip",
    "7z",
    "rar",
}


class ArchiveError(Exception):
    """Error controlado del motor de archivos comprimidos."""


class PasswordRequiredError(ArchiveError):
    """El archivo requiere una contraseña."""


class IncorrectPasswordError(ArchiveError):
    """La contraseña proporcionada es incorrecta."""


@dataclass
class ArchiveResult:
    archive_path: Path
    archive_format: str
    success: bool
    message: str


def _require_command(command: str) -> str:
    path = shutil.which(command)

    if not path:
        raise ArchiveError(
            f"No se encontró el motor requerido: {command}"
        )

    return path


def detect_archive_format(
    archive_path: str | Path,
) -> str:
    path = Path(
        archive_path
    ).expanduser().resolve()

    mapping = {
        ".zip": "zip",
        ".7z": "7z",
        ".rar": "rar",
    }

    archive_format = mapping.get(
        path.suffix.lower()
    )

    if archive_format is None:
        raise ArchiveError(
            "Formato no compatible. "
            "Se permiten ZIP, 7Z y RAR."
        )

    return archive_format


def _validate_sources(
    sources: Iterable[str | Path],
) -> list[Path]:
    result: list[Path] = []

    for value in sources:
        path = Path(
            value
        ).expanduser().resolve()

        if not path.exists():
            raise ArchiveError(
                f"No existe: {path}"
            )

        result.append(path)

    if not result:
        raise ArchiveError(
            "Debe seleccionar al menos un archivo o carpeta."
        )

    return result


def _prepare_destination(
    destination: str | Path,
    archive_format: str,
) -> Path:
    path = Path(
        destination
    ).expanduser().resolve()

    suffixes = {
        "zip": ".zip",
        "7z": ".7z",
        "rar": ".rar",
    }

    expected_suffix = suffixes[
        archive_format
    ]

    if path.suffix.lower() != expected_suffix:
        path = Path(
            str(path) + expected_suffix
        )

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    if path.exists():
        raise ArchiveError(
            f"El archivo de destino ya existe: {path}"
        )

    return path


def _run_command(
    command: list[str],
    cwd: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()

    if getattr(sys, "frozen", False):
        original = env.get("LD_LIBRARY_PATH_ORIG")

        if original is not None:
            env["LD_LIBRARY_PATH"] = original
        else:
            env.pop("LD_LIBRARY_PATH", None)

    try:
        return subprocess.run(
            command,
            cwd=cwd,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
            stdin=subprocess.DEVNULL,
        )

    except OSError as exc:
        raise ArchiveError(
            f"No fue posible iniciar el motor: {exc}"
        ) from exc


def _combined_output(
    process: subprocess.CompletedProcess[str],
) -> str:
    return (
        (process.stdout or "")
        + "\n"
        + (process.stderr or "")
    ).strip()


def _password_error(
    process: subprocess.CompletedProcess[str],
    password_supplied: bool,
) -> None:
    output = _combined_output(
        process
    ).lower()

    password_indicators = (
        "password",
        "wrong password",
        "incorrect password",
        "enter password",
        "encrypted",
        "wrong password?",
        "data error in encrypted file",
        "can not open encrypted archive",
    )

    looks_like_password_error = any(
        indicator in output
        for indicator in password_indicators
    )

    # 7-Zip puede terminar con "Break signaled" cuando
    # se le impide solicitar contraseña interactivamente.
    if "break signaled" in output:
        looks_like_password_error = True

    if not looks_like_password_error:
        return

    if password_supplied:
        raise IncorrectPasswordError(
            "La contraseña es incorrecta."
        )

    raise PasswordRequiredError(
        "El archivo está protegido y requiere una contraseña."
    )


def create_archive(
    sources: Iterable[str | Path],
    destination: str | Path,
    archive_format: str,
    password: str = "",
) -> ArchiveResult:
    archive_format = (
        archive_format
        .strip()
        .lower()
    )

    if archive_format not in SUPPORTED_FORMATS:
        raise ArchiveError(
            "Formato de compresión no compatible."
        )

    source_paths = _validate_sources(
        sources
    )

    archive_path = _prepare_destination(
        destination,
        archive_format,
    )

    common_parent = Path(
        os.path.commonpath(
            [
                str(path.parent)
                for path in source_paths
            ]
        )
    )

    relative_sources: list[str] = []

    for path in source_paths:
        try:
            relative = path.relative_to(
                common_parent
            )
        except ValueError:
            relative = path

        relative_sources.append(
            str(relative)
        )

    if archive_format == "zip":
        executable = _require_command(
            "zip"
        )

        command = [
            executable,
            "-r",
        ]

        if password:
            command.extend(
                [
                    "-P",
                    password,
                ]
            )

        command.append(
            str(archive_path)
        )

        command.extend(
            relative_sources
        )

    elif archive_format == "7z":
        executable = _require_command(
            "7z"
        )

        command = [
            executable,
            "a",
            "-y",
        ]

        if password:
            command.extend(
                [
                    f"-p{password}",
                    "-mhe=on",
                ]
            )

        command.append(
            str(archive_path)
        )

        command.extend(
            relative_sources
        )

    else:
        executable = _require_command(
            "rar"
        )

        command = [
            executable,
            "a",
            "-r",
            "-idq",
        ]

        if password:
            command.append(
                f"-hp{password}"
            )

        command.append(
            str(archive_path)
        )

        command.extend(
            relative_sources
        )

    process = _run_command(
        command,
        cwd=common_parent,
    )

    if process.returncode != 0:
        archive_path.unlink(
            missing_ok=True
        )

        raise ArchiveError(
            "No fue posible crear el archivo comprimido."
        )

    if not archive_path.exists():
        raise ArchiveError(
            "El motor terminó sin generar el archivo."
        )

    return ArchiveResult(
        archive_path=archive_path,
        archive_format=archive_format,
        success=True,
        message=(
            f"Archivo {archive_format.upper()} "
            "creado correctamente."
        ),
    )


def extract_archive(
    archive_path: str | Path,
    destination: str | Path,
    password: str = "",
) -> ArchiveResult:
    archive = Path(
        archive_path
    ).expanduser().resolve()

    if not archive.exists():
        raise ArchiveError(
            "El archivo comprimido no existe."
        )

    if not archive.is_file():
        raise ArchiveError(
            "La ruta indicada no es un archivo."
        )

    archive_format = detect_archive_format(
        archive
    )

    output_directory = Path(
        destination
    ).expanduser().resolve()

    output_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    if archive_format == "zip":
        executable = _require_command(
            "unzip"
        )

        command = [
            executable,
        ]

        if password:
            command.extend(
                [
                    "-P",
                    password,
                ]
            )

        command.extend(
            [
                "-o",
                str(archive),
                "-d",
                str(output_directory),
            ]
        )

    elif archive_format == "7z":
        executable = _require_command(
            "7z"
        )

        command = [
            executable,
            "x",
            "-y",
            f"-o{output_directory}",
        ]

        if password:
            command.append(
                f"-p{password}"
            )
        else:
            command.append(
                "-p"
            )

        command.append(
            str(archive)
        )

    else:
        executable = _require_command(
            "unrar"
        )

        command = [
            executable,
            "x",
            "-o+",
            "-idq",
        ]

        if password:
            command.append(
                f"-p{password}"
            )
        else:
            command.append(
                "-p-"
            )

        command.extend(
            [
                str(archive),
                str(output_directory) + "/",
            ]
        )

    process = _run_command(
        command
    )

    if process.returncode != 0:
        _password_error(
            process,
            password_supplied=bool(password),
        )

        raise ArchiveError(
            "No fue posible extraer el archivo. "
            "El archivo puede estar dañado o ser incompatible."
        )

    return ArchiveResult(
        archive_path=archive,
        archive_format=archive_format,
        success=True,
        message=(
            f"Archivo {archive_format.upper()} "
            "extraído correctamente."
        ),
    )


def list_archive(
    archive_path: str | Path,
    password: str = "",
) -> str:
    archive = Path(
        archive_path
    ).expanduser().resolve()

    if not archive.exists():
        raise ArchiveError(
            "El archivo comprimido no existe."
        )

    archive_format = detect_archive_format(
        archive
    )

    if archive_format == "zip":
        executable = _require_command(
            "unzip"
        )

        command = [
            executable,
            "-l",
            str(archive),
        ]

    elif archive_format == "7z":
        executable = _require_command(
            "7z"
        )

        command = [
            executable,
            "l",
        ]

        if password:
            command.append(
                f"-p{password}"
            )
        else:
            command.append(
                "-p"
            )

        command.append(
            str(archive)
        )

    else:
        executable = _require_command(
            "unrar"
        )

        command = [
            executable,
            "l",
        ]

        if password:
            command.append(
                f"-p{password}"
            )
        else:
            command.append(
                "-p-"
            )

        command.append(
            str(archive)
        )

    process = _run_command(
        command
    )

    if process.returncode != 0:
        _password_error(
            process,
            password_supplied=bool(password),
        )

        raise ArchiveError(
            "No fue posible leer el contenido del archivo."
        )

    return process.stdout


def test_archive(
    archive_path: str | Path,
    password: str = "",
) -> bool:
    archive = Path(
        archive_path
    ).expanduser().resolve()

    if not archive.exists():
        raise ArchiveError(
            "El archivo comprimido no existe."
        )

    archive_format = detect_archive_format(
        archive
    )

    if archive_format == "zip":
        executable = _require_command(
            "unzip"
        )

        command = [
            executable,
            "-t",
        ]

        if password:
            command.extend(
                [
                    "-P",
                    password,
                ]
            )

        command.append(
            str(archive)
        )

    elif archive_format == "7z":
        executable = _require_command(
            "7z"
        )

        command = [
            executable,
            "t",
        ]

        if password:
            command.append(
                f"-p{password}"
            )
        else:
            command.append(
                "-p"
            )

        command.append(
            str(archive)
        )

    else:
        executable = _require_command(
            "unrar"
        )

        command = [
            executable,
            "t",
            "-idq",
        ]

        if password:
            command.append(
                f"-p{password}"
            )
        else:
            command.append(
                "-p-"
            )

        command.append(
            str(archive)
        )

    process = _run_command(
        command
    )

    if process.returncode != 0:
        _password_error(
            process,
            password_supplied=bool(password),
        )

        raise ArchiveError(
            "El archivo está dañado o no puede verificarse."
        )

    return True
