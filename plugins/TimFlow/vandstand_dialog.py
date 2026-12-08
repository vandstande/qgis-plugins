# -*- coding: utf-8 -*-
"""Lille dialog til 'Tilføj vandstande': navn på laget og valg af label."""

from qgis.PyQt.QtCore import QSettings
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QVBoxLayout,
)
from qgis.core import (
    QgsPalLayerSettings,
    QgsTextBufferSettings,
    QgsTextFormat,
    QgsVectorLayerSimpleLabeling,
)

SETTINGS_LABEL_KEY = "TimFlow/vandstand_label"


class VandstandDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Nyt vandstandslag")
        self.setMinimumWidth(340)

        lay = QVBoxLayout(self)
        form = QFormLayout()
        self.name_edit = QLineEdit()
        form.addRow("Navn på laget:", self.name_edit)
        lay.addLayout(form)

        self.chk_label = QCheckBox("Tilføj label (viser kote)")
        self.chk_label.setChecked(
            str(QSettings().value(SETTINGS_LABEL_KEY, "false")).lower() in ("true", "1")
        )
        lay.addWidget(self.chk_label)

        bb = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)

    def values(self):
        """Returnerer (navn, tilføj_label) og husker valget af label."""
        QSettings().setValue(SETTINGS_LABEL_KEY, self.chk_label.isChecked())
        return self.name_edit.text().strip(), self.chk_label.isChecked()


def saet_kote_label(layer):
    """Slår labels til på laget, så hvert punkt viser sin kote (2 decimaler)."""
    pal = QgsPalLayerSettings()
    pal.fieldName = 'format_number("kote", 2)'
    pal.isExpression = True

    fmt = QgsTextFormat()
    fmt.setSize(9)
    fmt.setColor(QColor("#0E2A3B"))
    buf = QgsTextBufferSettings()
    buf.setEnabled(True)
    buf.setSize(0.8)
    buf.setColor(QColor("white"))
    fmt.setBuffer(buf)
    pal.setFormat(fmt)

    layer.setLabeling(QgsVectorLayerSimpleLabeling(pal))
    layer.setLabelsEnabled(True)
    layer.triggerRepaint()
