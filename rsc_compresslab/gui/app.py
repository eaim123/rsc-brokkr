from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from rsc_compresslab.core.archive import (
    ArchiveError,
    IncorrectPasswordError,
    PasswordRequiredError,
    create_archive,
    detect_archive_format,
    extract_archive,
    list_archive,
    test_archive,
)


VERSION = "0.1.0"
DESKTOP = Path.home() / "Desktop"

ASSET_DIR = (
    Path(__file__)
    .resolve()
    .parent
    .parent
    / "assets"
)

APP_LOGO = (
    ASSET_DIR
    / "rsc-compresslab-logo.png"
)


class CompressLabWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.selected_sources: list[Path] = []

        self.setWindowTitle(
            f"RSC CompressLab {VERSION}"
        )

        if APP_LOGO.is_file():
            self.setWindowIcon(
                QIcon(str(APP_LOGO))
            )

        self.resize(
            1180,
            820,
        )

        self.setMinimumSize(
            900,
            650,
        )

        self.build_ui()
        self.apply_style()


    def build_ui(self):
        scroll = QScrollArea()

        scroll.setWidgetResizable(
            True
        )

        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        content = QWidget()

        scroll.setWidget(
            content
        )

        self.setCentralWidget(
            scroll
        )

        root = QVBoxLayout(
            content
        )

        root.setContentsMargins(
            34,
            28,
            34,
            28,
        )

        root.setSpacing(
            18
        )

        # =====================================================
        # HEADER
        # =====================================================

        header = QHBoxLayout()

        title_box = QVBoxLayout()

        title = QLabel(
            "RSC CompressLab"
        )

        title.setObjectName(
            "mainTitle"
        )

        subtitle = QLabel(
            "Compression & Archive Laboratory"
        )

        subtitle.setObjectName(
            "subtitle"
        )

        title_box.addWidget(
            title
        )

        title_box.addWidget(
            subtitle
        )

        header.addLayout(
            title_box
        )

        header.addStretch()

        version = QLabel(
            f"Version {VERSION}"
        )

        version.setObjectName(
            "versionLabel"
        )

        header.addWidget(
            version
        )

        root.addLayout(
            header
        )

        separator = QFrame()

        separator.setFrameShape(
            QFrame.Shape.HLine
        )

        separator.setObjectName(
            "separator"
        )

        root.addWidget(
            separator
        )

        # =====================================================
        # MODE BUTTONS
        # =====================================================

        mode_row = QHBoxLayout()

        self.compress_mode_button = QPushButton(
            "Comprimir"
        )

        self.extract_mode_button = QPushButton(
            "Descomprimir"
        )

        self.inspect_mode_button = QPushButton(
            "Contenido"
        )

        self.compress_mode_button.setObjectName(
            "modeButtonActive"
        )

        self.extract_mode_button.setObjectName(
            "modeButton"
        )

        self.inspect_mode_button.setObjectName(
            "modeButton"
        )

        self.compress_mode_button.clicked.connect(
            lambda: self.change_mode(0)
        )

        self.extract_mode_button.clicked.connect(
            lambda: self.change_mode(1)
        )

        self.inspect_mode_button.clicked.connect(
            lambda: self.change_mode(2)
        )

        mode_row.addWidget(
            self.compress_mode_button
        )

        mode_row.addWidget(
            self.extract_mode_button
        )

        mode_row.addWidget(
            self.inspect_mode_button
        )

        mode_row.addStretch()

        root.addLayout(
            mode_row
        )

        # =====================================================
        # STACK
        # =====================================================

        self.stack = QStackedWidget()

        self.compress_page = QWidget()
        self.extract_page = QWidget()
        self.inspect_page = QWidget()

        self.stack.addWidget(
            self.compress_page
        )

        self.stack.addWidget(
            self.extract_page
        )

        self.stack.addWidget(
            self.inspect_page
        )

        root.addWidget(
            self.stack
        )

        self.build_compress_page()
        self.build_extract_page()
        self.build_inspect_page()

        # =====================================================
        # STATUS
        # =====================================================

        status_row = QHBoxLayout()

        self.status_label = QLabel(
            "Estado: Listo"
        )

        self.status_label.setObjectName(
            "statusLabel"
        )

        status_row.addWidget(
            self.status_label
        )

        status_row.addStretch()

        root.addLayout(
            status_row
        )

        # =====================================================
        # FOOTER
        # =====================================================

        footer = QFrame()

        footer.setObjectName(
            "footer"
        )

        footer_layout = QHBoxLayout(
            footer
        )

        footer_layout.setContentsMargins(
            16,
            10,
            16,
            10,
        )

        footer_brand = QLabel(
            "RSC CompressLab"
        )

        footer_brand.setObjectName(
            "footerBrand"
        )

        footer_center = QLabel(
            "Compression & Archive Laboratory"
        )

        footer_center.setObjectName(
            "footerLabel"
        )

        footer_right = QLabel(
            f"Desarrollado por Eddy Infante M  •  Versión {VERSION}"
        )

        footer_right.setObjectName(
            "footerLabel"
        )

        footer_layout.addWidget(
            footer_brand
        )

        footer_layout.addStretch()

        footer_layout.addWidget(
            footer_center
        )

        footer_layout.addStretch()

        footer_layout.addWidget(
            footer_right
        )

        root.addWidget(
            footer
        )


    def build_compress_page(self):
        layout = QVBoxLayout(
            self.compress_page
        )

        layout.setContentsMargins(
            0,
            6,
            0,
            0,
        )

        layout.setSpacing(
            16
        )

        panel = QFrame()

        panel.setObjectName(
            "panel"
        )

        panel_layout = QVBoxLayout(
            panel
        )

        panel_layout.setContentsMargins(
            24,
            22,
            24,
            24,
        )

        panel_layout.setSpacing(
            14
        )

        title = QLabel(
            "Crear archivo comprimido"
        )

        title.setObjectName(
            "panelTitle"
        )

        description = QLabel(
            "Seleccione uno o varios archivos o carpetas, "
            "elija ZIP, 7Z o RAR y defina una contraseña opcional."
        )

        description.setWordWrap(
            True
        )

        description.setObjectName(
            "panelDescription"
        )

        panel_layout.addWidget(
            title
        )

        panel_layout.addWidget(
            description
        )

        # -------------------------------------------------
        # SOURCES
        # -------------------------------------------------

        sources_label = QLabel(
            "Archivos y carpetas"
        )

        sources_label.setObjectName(
            "fieldLabel"
        )

        panel_layout.addWidget(
            sources_label
        )

        self.sources_list = QListWidget()

        self.sources_list.setMinimumHeight(
            170
        )

        panel_layout.addWidget(
            self.sources_list
        )

        source_buttons = QHBoxLayout()

        add_files = QPushButton(
            "Agregar archivos"
        )

        add_folder = QPushButton(
            "Agregar carpeta"
        )

        remove_selected = QPushButton(
            "Eliminar seleccionado"
        )

        clear_sources = QPushButton(
            "Limpiar"
        )

        add_files.clicked.connect(
            self.select_files
        )

        add_folder.clicked.connect(
            self.select_folder
        )

        remove_selected.clicked.connect(
            self.remove_selected_source
        )

        clear_sources.clicked.connect(
            self.clear_sources
        )

        source_buttons.addWidget(
            add_files
        )

        source_buttons.addWidget(
            add_folder
        )

        source_buttons.addWidget(
            remove_selected
        )

        source_buttons.addWidget(
            clear_sources
        )

        source_buttons.addStretch()

        panel_layout.addLayout(
            source_buttons
        )

        # -------------------------------------------------
        # FORMAT
        # -------------------------------------------------

        format_row = QHBoxLayout()

        format_label = QLabel(
            "Formato"
        )

        format_label.setObjectName(
            "fieldLabel"
        )

        self.compress_format = QComboBox()

        self.compress_format.addItem(
            "ZIP",
            "zip",
        )

        self.compress_format.addItem(
            "7Z",
            "7z",
        )

        self.compress_format.addItem(
            "RAR",
            "rar",
        )

        self.compress_format.setMinimumWidth(
            190
        )

        format_row.addWidget(
            format_label
        )

        format_row.addWidget(
            self.compress_format
        )

        format_row.addStretch()

        panel_layout.addLayout(
            format_row
        )

        # -------------------------------------------------
        # OUTPUT
        # -------------------------------------------------

        output_label = QLabel(
            "Archivo de salida"
        )

        output_label.setObjectName(
            "fieldLabel"
        )

        panel_layout.addWidget(
            output_label
        )

        output_row = QHBoxLayout()

        self.compress_output = QLineEdit()

        self.compress_output.setPlaceholderText(
            str(
                DESKTOP
                / "archivo.zip"
            )
        )

        browse_output = QPushButton(
            "Examinar"
        )

        browse_output.clicked.connect(
            self.select_output_archive
        )

        output_row.addWidget(
            self.compress_output,
            1,
        )

        output_row.addWidget(
            browse_output
        )

        panel_layout.addLayout(
            output_row
        )

        # -------------------------------------------------
        # PASSWORD
        # -------------------------------------------------

        password_label = QLabel(
            "Contraseña opcional"
        )

        password_label.setObjectName(
            "fieldLabel"
        )

        panel_layout.addWidget(
            password_label
        )

        password_row = QHBoxLayout()

        self.compress_password = QLineEdit()

        self.compress_password.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.compress_password.setPlaceholderText(
            "Sin contraseña"
        )

        self.compress_show_password = QPushButton(
            "Mostrar"
        )

        self.compress_show_password.setCheckable(
            True
        )

        self.compress_show_password.clicked.connect(
            self.toggle_compress_password
        )

        password_row.addWidget(
            self.compress_password,
            1,
        )

        password_row.addWidget(
            self.compress_show_password
        )

        panel_layout.addLayout(
            password_row
        )

        password_note = QLabel(
            "RSC CompressLab no almacena la contraseña."
        )

        password_note.setObjectName(
            "helperText"
        )

        panel_layout.addWidget(
            password_note
        )

        # -------------------------------------------------
        # ACTION
        # -------------------------------------------------

        action_row = QHBoxLayout()

        action_row.addStretch()

        create_button = QPushButton(
            "CREAR ARCHIVO"
        )

        create_button.setObjectName(
            "primaryButton"
        )

        create_button.clicked.connect(
            self.create_archive_action
        )

        action_row.addWidget(
            create_button
        )

        panel_layout.addLayout(
            action_row
        )

        layout.addWidget(
            panel
        )


    def build_extract_page(self):
        layout = QVBoxLayout(
            self.extract_page
        )

        layout.setContentsMargins(
            0,
            6,
            0,
            0,
        )

        panel = QFrame()

        panel.setObjectName(
            "panel"
        )

        panel_layout = QVBoxLayout(
            panel
        )

        panel_layout.setContentsMargins(
            24,
            22,
            24,
            24,
        )

        panel_layout.setSpacing(
            14
        )

        title = QLabel(
            "Descomprimir archivo"
        )

        title.setObjectName(
            "panelTitle"
        )

        description = QLabel(
            "Seleccione un archivo ZIP, 7Z o RAR. "
            "El formato se detectará automáticamente."
        )

        description.setWordWrap(
            True
        )

        description.setObjectName(
            "panelDescription"
        )

        panel_layout.addWidget(
            title
        )

        panel_layout.addWidget(
            description
        )

        archive_label = QLabel(
            "Archivo comprimido"
        )

        archive_label.setObjectName(
            "fieldLabel"
        )

        panel_layout.addWidget(
            archive_label
        )

        archive_row = QHBoxLayout()

        self.extract_archive_path = QLineEdit()

        self.extract_archive_path.setReadOnly(
            True
        )

        browse_archive = QPushButton(
            "Seleccionar"
        )

        browse_archive.clicked.connect(
            self.select_archive_to_extract
        )

        archive_row.addWidget(
            self.extract_archive_path,
            1,
        )

        archive_row.addWidget(
            browse_archive
        )

        panel_layout.addLayout(
            archive_row
        )

        self.extract_format_label = QLabel(
            "Formato detectado: —"
        )

        self.extract_format_label.setObjectName(
            "helperText"
        )

        panel_layout.addWidget(
            self.extract_format_label
        )

        destination_label = QLabel(
            "Carpeta de destino"
        )

        destination_label.setObjectName(
            "fieldLabel"
        )

        panel_layout.addWidget(
            destination_label
        )

        destination_row = QHBoxLayout()

        self.extract_destination = QLineEdit()

        browse_destination = QPushButton(
            "Examinar"
        )

        browse_destination.clicked.connect(
            self.select_extract_destination
        )

        destination_row.addWidget(
            self.extract_destination,
            1,
        )

        destination_row.addWidget(
            browse_destination
        )

        panel_layout.addLayout(
            destination_row
        )

        password_label = QLabel(
            "Contraseña"
        )

        password_label.setObjectName(
            "fieldLabel"
        )

        panel_layout.addWidget(
            password_label
        )

        password_row = QHBoxLayout()

        self.extract_password = QLineEdit()

        self.extract_password.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.extract_password.setPlaceholderText(
            "Solo si el archivo está protegido"
        )

        self.extract_show_password = QPushButton(
            "Mostrar"
        )

        self.extract_show_password.setCheckable(
            True
        )

        self.extract_show_password.clicked.connect(
            self.toggle_extract_password
        )

        password_row.addWidget(
            self.extract_password,
            1,
        )

        password_row.addWidget(
            self.extract_show_password
        )

        panel_layout.addLayout(
            password_row
        )

        action_row = QHBoxLayout()

        action_row.addStretch()

        extract_button = QPushButton(
            "EXTRAER"
        )

        extract_button.setObjectName(
            "primaryButton"
        )

        extract_button.clicked.connect(
            self.extract_archive_action
        )

        action_row.addWidget(
            extract_button
        )

        panel_layout.addLayout(
            action_row
        )

        layout.addWidget(
            panel
        )


    def build_inspect_page(self):
        layout = QVBoxLayout(
            self.inspect_page
        )

        layout.setContentsMargins(
            0,
            6,
            0,
            0,
        )

        panel = QFrame()

        panel.setObjectName(
            "panel"
        )

        panel_layout = QVBoxLayout(
            panel
        )

        panel_layout.setContentsMargins(
            24,
            22,
            24,
            24,
        )

        panel_layout.setSpacing(
            14
        )

        title = QLabel(
            "Contenido del archivo"
        )

        title.setObjectName(
            "panelTitle"
        )

        description = QLabel(
            "Inspeccione la estructura interna del archivo "
            "antes de realizar la extracción."
        )

        description.setWordWrap(
            True
        )

        description.setObjectName(
            "panelDescription"
        )

        panel_layout.addWidget(
            title
        )

        panel_layout.addWidget(
            description
        )

        archive_row = QHBoxLayout()

        self.inspect_archive_path = QLineEdit()

        self.inspect_archive_path.setReadOnly(
            True
        )

        browse_archive = QPushButton(
            "Seleccionar archivo"
        )

        browse_archive.clicked.connect(
            self.select_archive_to_inspect
        )

        archive_row.addWidget(
            self.inspect_archive_path,
            1,
        )

        archive_row.addWidget(
            browse_archive
        )

        panel_layout.addLayout(
            archive_row
        )

        password_row = QHBoxLayout()

        self.inspect_password = QLineEdit()

        self.inspect_password.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.inspect_password.setPlaceholderText(
            "Contraseña opcional"
        )

        read_button = QPushButton(
            "LEER CONTENIDO"
        )

        read_button.setObjectName(
            "primaryButton"
        )

        read_button.clicked.connect(
            self.inspect_archive_action
        )

        password_row.addWidget(
            self.inspect_password,
            1,
        )

        password_row.addWidget(
            read_button
        )

        panel_layout.addLayout(
            password_row
        )

        self.inspect_text = QTextEdit()

        self.inspect_text.setReadOnly(
            True
        )

        self.inspect_text.setMinimumHeight(
            340
        )

        panel_layout.addWidget(
            self.inspect_text
        )

        layout.addWidget(
            panel
        )


    def apply_style(self):
        self.setStyleSheet(
            """
            QMainWindow,
            QWidget {
                background-color: #050b12;
                color: #edf6fc;
                font-family: "Segoe UI";
                font-size: 14px;
            }

            QScrollArea {
                border: none;
                background: #050b12;
            }

            QLabel#mainTitle {
                font-size: 30px;
                font-weight: 800;
                color: #edf6fc;
            }

            QLabel#subtitle {
                color: #8fa7b8;
                font-size: 14px;
            }

            QLabel#versionLabel {
                color: #8fa7b8;
                padding: 6px 12px;
                border: 1px solid #1c3448;
                border-radius: 12px;
                background: #07111b;
            }

            QLabel#appThumbnail {
                background-color: #07111b;
                border: 1px solid #24445d;
                border-radius: 12px;
                padding: 4px;
            }

            QFrame#separator {
                color: #1c3448;
                background: #1c3448;
                max-height: 1px;
            }

            QFrame#panel {
                background-color: #091522;
                border: 1px solid #1c3448;
                border-radius: 14px;
            }

            QLabel#panelTitle {
                font-size: 22px;
                font-weight: 700;
                color: #edf6fc;
            }

            QLabel#panelDescription {
                color: #8fa7b8;
                font-size: 14px;
            }

            QLabel#fieldLabel {
                color: #c7d8e5;
                font-weight: 650;
                margin-top: 4px;
            }

            QLabel#helperText {
                color: #7890a2;
                font-size: 12px;
            }

            QLabel#statusLabel {
                color: #4cff91;
                font-weight: 600;
            }

            QFrame#footer {
                background-color: #07111b;
                border: 1px solid #1c3448;
                border-radius: 8px;
            }

            QLabel#footerBrand {
                color: #58d8ff;
                font-size: 12px;
                font-weight: 700;
                background: transparent;
                border: none;
            }

            QLabel#footerLabel {
                color: #6f8799;
                font-size: 12px;
                background: transparent;
                border: none;
            }

            QLineEdit,
            QComboBox,
            QListWidget,
            QTextEdit {
                background-color: #07111b;
                color: #edf6fc;
                border: 1px solid #24445d;
                border-radius: 8px;
                padding: 9px;
                selection-background-color: #00a8ff;
                selection-color: #001018;
            }

            QLineEdit:focus,
            QComboBox:focus,
            QListWidget:focus,
            QTextEdit:focus {
                border: 1px solid #00a8ff;
            }

            QComboBox::drop-down {
                border: none;
                width: 26px;
            }

            QListWidget {
                padding: 6px;
            }

            QPushButton {
                background-color: #0d1c2a;
                color: #dce9f2;
                border: 1px solid #28516d;
                border-radius: 8px;
                padding: 10px 16px;
                font-weight: 600;
            }

            QPushButton:hover {
                background-color: #12314a;
                border: 1px solid #00a8ff;
                color: #58d8ff;
            }

            QPushButton:pressed {
                background-color: #07111b;
            }

            QPushButton#primaryButton {
                background-color: #00a8ff;
                color: #001018;
                border: 1px solid #00a8ff;
                font-weight: 800;
                padding: 11px 22px;
            }

            QPushButton#primaryButton:hover {
                background-color: #58d8ff;
                border: 1px solid #58d8ff;
            }

            QPushButton#modeButton {
                background-color: #07111b;
                color: #91a8b8;
                border: 1px solid #1f3a4e;
                padding: 10px 20px;
            }

            QPushButton#modeButton:hover {
                color: #58d8ff;
                border: 1px solid #00a8ff;
            }

            QPushButton#modeButtonActive {
                background-color: rgba(0, 168, 255, 0.16);
                color: #58d8ff;
                border: 1px solid #00a8ff;
                padding: 10px 20px;
                font-weight: 700;
            }

            QScrollBar:vertical {
                background: #07111b;
                width: 12px;
                margin: 0;
            }

            QScrollBar::handle:vertical {
                background: #24445d;
                min-height: 30px;
                border-radius: 6px;
            }

            QScrollBar::handle:vertical:hover {
                background: #00a8ff;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0;
            }
            """
        )


    def change_mode(self, index):
        self.stack.setCurrentIndex(
            index
        )

        buttons = [
            self.compress_mode_button,
            self.extract_mode_button,
            self.inspect_mode_button,
        ]

        for position, button in enumerate(
            buttons
        ):
            if position == index:
                button.setObjectName(
                    "modeButtonActive"
                )
            else:
                button.setObjectName(
                    "modeButton"
                )

            button.style().unpolish(
                button
            )

            button.style().polish(
                button
            )


    def select_files(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self,
            "Seleccionar archivos",
            str(DESKTOP),
        )

        for value in paths:
            path = Path(
                value
            ).resolve()

            if path not in self.selected_sources:
                self.selected_sources.append(
                    path
                )

        self.refresh_sources()


    def select_folder(self):
        value = QFileDialog.getExistingDirectory(
            self,
            "Seleccionar carpeta",
            str(DESKTOP),
        )

        if not value:
            return

        path = Path(
            value
        ).resolve()

        if path not in self.selected_sources:
            self.selected_sources.append(
                path
            )

        self.refresh_sources()


    def remove_selected_source(self):
        row = self.sources_list.currentRow()

        if row < 0:
            return

        self.selected_sources.pop(
            row
        )

        self.refresh_sources()


    def clear_sources(self):
        self.selected_sources.clear()

        self.refresh_sources()


    def refresh_sources(self):
        self.sources_list.clear()

        for path in self.selected_sources:
            self.sources_list.addItem(
                str(path)
            )


    def select_output_archive(self):
        archive_format = (
            self.compress_format
            .currentData()
        )

        suffix = {
            "zip": ".zip",
            "7z": ".7z",
            "rar": ".rar",
        }[
            archive_format
        ]

        value, _ = QFileDialog.getSaveFileName(
            self,
            "Guardar archivo comprimido",
            str(
                DESKTOP
                / f"archivo{suffix}"
            ),
            f"{archive_format.upper()} (*{suffix})",
        )

        if value:
            self.compress_output.setText(
                value
            )


    def toggle_compress_password(self):
        if self.compress_show_password.isChecked():
            self.compress_password.setEchoMode(
                QLineEdit.EchoMode.Normal
            )

            self.compress_show_password.setText(
                "Ocultar"
            )

        else:
            self.compress_password.setEchoMode(
                QLineEdit.EchoMode.Password
            )

            self.compress_show_password.setText(
                "Mostrar"
            )


    def toggle_extract_password(self):
        if self.extract_show_password.isChecked():
            self.extract_password.setEchoMode(
                QLineEdit.EchoMode.Normal
            )

            self.extract_show_password.setText(
                "Ocultar"
            )

        else:
            self.extract_password.setEchoMode(
                QLineEdit.EchoMode.Password
            )

            self.extract_show_password.setText(
                "Mostrar"
            )


    def create_archive_action(self):
        if not self.selected_sources:
            QMessageBox.warning(
                self,
                "RSC CompressLab",
                "Seleccione al menos un archivo o carpeta.",
            )
            return

        destination = (
            self.compress_output
            .text()
            .strip()
        )

        if not destination:
            QMessageBox.warning(
                self,
                "RSC CompressLab",
                "Indique el archivo de salida.",
            )
            return

        archive_format = (
            self.compress_format
            .currentData()
        )

        password = (
            self.compress_password
            .text()
        )

        self.status_label.setText(
            "Estado: Comprimiendo..."
        )

        QApplication.processEvents()

        try:
            result = create_archive(
                sources=self.selected_sources,
                destination=destination,
                archive_format=archive_format,
                password=password,
            )

        except ArchiveError as exc:
            self.status_label.setText(
                "Estado: Error"
            )

            QMessageBox.critical(
                self,
                "RSC CompressLab",
                str(exc),
            )

            return

        self.status_label.setText(
            "Estado: Archivo creado"
        )

        QMessageBox.information(
            self,
            "RSC CompressLab",
            (
                f"{result.message}\n\n"
                f"{result.archive_path}"
            ),
        )


    def select_archive_to_extract(self):
        value, _ = QFileDialog.getOpenFileName(
            self,
            "Seleccionar archivo comprimido",
            str(DESKTOP),
            (
                "Archivos comprimidos "
                "(*.zip *.7z *.rar)"
            ),
        )

        if not value:
            return

        self.extract_archive_path.setText(
            value
        )

        archive = Path(
            value
        )

        try:
            archive_format = detect_archive_format(
                archive
            )

            self.extract_format_label.setText(
                "Formato detectado: "
                f"{archive_format.upper()}"
            )

        except ArchiveError:
            self.extract_format_label.setText(
                "Formato detectado: No compatible"
            )

        default_destination = (
            archive.parent
            / archive.stem
        )

        self.extract_destination.setText(
            str(default_destination)
        )


    def select_extract_destination(self):
        value = QFileDialog.getExistingDirectory(
            self,
            "Seleccionar carpeta de destino",
            str(DESKTOP),
        )

        if value:
            self.extract_destination.setText(
                value
            )


    def extract_archive_action(self):
        archive_path = (
            self.extract_archive_path
            .text()
            .strip()
        )

        destination = (
            self.extract_destination
            .text()
            .strip()
        )

        password = (
            self.extract_password
            .text()
        )

        if not archive_path:
            QMessageBox.warning(
                self,
                "RSC CompressLab",
                "Seleccione un archivo comprimido.",
            )
            return

        if not destination:
            QMessageBox.warning(
                self,
                "RSC CompressLab",
                "Seleccione la carpeta de destino.",
            )
            return

        self.status_label.setText(
            "Estado: Extrayendo..."
        )

        QApplication.processEvents()

        try:
            result = extract_archive(
                archive_path=archive_path,
                destination=destination,
                password=password,
            )

        except PasswordRequiredError:
            self.status_label.setText(
                "Estado: Contraseña requerida"
            )

            QMessageBox.warning(
                self,
                "RSC CompressLab",
                "El archivo requiere una contraseña.",
            )

            return

        except IncorrectPasswordError:
            self.status_label.setText(
                "Estado: Contraseña incorrecta"
            )

            QMessageBox.critical(
                self,
                "RSC CompressLab",
                "La contraseña es incorrecta.",
            )

            return

        except ArchiveError as exc:
            self.status_label.setText(
                "Estado: Error"
            )

            QMessageBox.critical(
                self,
                "RSC CompressLab",
                str(exc),
            )

            return

        self.status_label.setText(
            "Estado: Extracción completada"
        )

        QMessageBox.information(
            self,
            "RSC CompressLab",
            (
                f"{result.message}\n\n"
                f"Destino:\n{destination}"
            ),
        )


    def select_archive_to_inspect(self):
        value, _ = QFileDialog.getOpenFileName(
            self,
            "Seleccionar archivo comprimido",
            str(DESKTOP),
            (
                "Archivos comprimidos "
                "(*.zip *.7z *.rar)"
            ),
        )

        if value:
            self.inspect_archive_path.setText(
                value
            )


    def inspect_archive_action(self):
        archive_path = (
            self.inspect_archive_path
            .text()
            .strip()
        )

        password = (
            self.inspect_password
            .text()
        )

        if not archive_path:
            QMessageBox.warning(
                self,
                "RSC CompressLab",
                "Seleccione un archivo comprimido.",
            )
            return

        self.status_label.setText(
            "Estado: Leyendo contenido..."
        )

        QApplication.processEvents()

        try:
            archive_format = detect_archive_format(
                archive_path
            )

            test_archive(
                archive_path,
                password=password,
            )

            content = list_archive(
                archive_path,
                password=password,
            )

        except PasswordRequiredError:
            self.status_label.setText(
                "Estado: Contraseña requerida"
            )

            QMessageBox.warning(
                self,
                "RSC CompressLab",
                "El archivo requiere una contraseña.",
            )

            return

        except IncorrectPasswordError:
            self.status_label.setText(
                "Estado: Contraseña incorrecta"
            )

            QMessageBox.critical(
                self,
                "RSC CompressLab",
                "La contraseña es incorrecta.",
            )

            return

        except ArchiveError as exc:
            self.status_label.setText(
                "Estado: Error"
            )

            QMessageBox.critical(
                self,
                "RSC CompressLab",
                str(exc),
            )

            return

        self.inspect_text.setPlainText(
            (
                f"Formato detectado: "
                f"{archive_format.upper()}\n"
                f"{'=' * 72}\n\n"
                f"{content}"
            )
        )

        self.status_label.setText(
            "Estado: Contenido cargado"
        )


def main():
    app = QApplication(
        sys.argv
    )

    app.setStyle(
        "Fusion"
    )

    window = CompressLabWindow()

    window.show()

    sys.exit(
        app.exec()
    )


if __name__ == "__main__":
    main()
