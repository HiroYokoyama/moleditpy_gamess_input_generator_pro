"""Builds the option groups from choices; any keyword it has no control for is kept."""

from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from .constants import BUILDER_TABS, ESP_FIELDS, LEAVE_OUT
from .group_builder import (
    apply_fields,
    basis_defaults,
    format_groups,
    get_option,
    needs_spherical,
    normalize_for_builder,
    parse_groups,
    set_option,
)
from .wheel_guard import install_wheel_guard

TRUE_VALUES = (".TRUE.", ".T.", "TRUE", "T")


class GamessGroupBuilderDialog(QDialog):
    def __init__(self, parent=None, groups_text=""):
        super().__init__(parent)
        self.setWindowTitle("GAMESS Group Builder")
        self.resize(560, 520)
        self.widgets = {}
        self._groups = []
        self._loaded = {}  # what each control showed after load_groups()
        self._shown = {}  # the same, with what a change of the basis set put there
        self._setup_ui()
        self.load_groups(groups_text)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        for tab_name, fields in BUILDER_TABS.items():
            page = QWidget()
            form = QFormLayout(page)
            for label, group, key, kind, choices in fields:
                self._add_field(form, label, group, key, kind, choices)
            if tab_name == "Properties":
                self.esp_check = QCheckBox(
                    "Fitted charges: $ELPOT IEPOT=1 WHERE=PDC OUTPUT=BOTH, "
                    "$PDC PTSEL=CHELPG CONSTR=CHARGE"
                )
                self.esp_check.toggled.connect(self.refresh_preview)
                form.addRow(self.esp_check)
            self.tabs.addTab(page, tab_name)
        install_wheel_guard(self.tabs)
        layout.addWidget(self.tabs)
        layout.addWidget(QLabel("Groups:"))
        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        self.preview.setFont(QFont("Courier New", 9))
        self.preview.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        self.preview.setFixedHeight(120)
        layout.addWidget(self.preview)
        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        apply_button = QPushButton("Apply")
        apply_button.setDefault(True)
        apply_button.clicked.connect(self.accept)
        buttons.addWidget(cancel)
        buttons.addWidget(apply_button)
        layout.addLayout(buttons)

    def _add_field(self, form, label, group, key, kind, choices):
        if kind in ("check", "value"):
            widget = QCheckBox(label)
            widget.toggled.connect(self.refresh_preview)
            form.addRow(widget)
        else:
            widget = QComboBox()
            widget.addItem(LEAVE_OUT, "")
            if kind == "map":
                for text, value in choices.items():
                    widget.addItem(text, value)
            else:
                for value in choices:
                    widget.addItem(value, value)
            if (group, key) == ("BASIS", "GBASIS"):
                widget.currentIndexChanged.connect(self._basis_changed)
            widget.currentIndexChanged.connect(self.refresh_preview)
            form.addRow(label, widget)
        self.widgets[(group, key)] = (widget, kind, choices)

    def load_groups(self, text):
        """Show text in the controls; a ValueError leaves them as they were."""
        groups = parse_groups(text)
        self._groups = groups
        for (group, key), (widget, kind, choices) in self.widgets.items():
            value = get_option(groups, group, key)
            widget.blockSignals(True)
            if kind == "check":
                widget.setChecked(str(value).upper() in TRUE_VALUES)
            elif kind == "value":
                widget.setChecked(value == choices)
            else:
                index = widget.findData(value if value is not None else "")
                if index < 0:
                    widget.addItem(value, value)
                    index = widget.count() - 1
                widget.setCurrentIndex(index)
            widget.blockSignals(False)
            self._loaded[(group, key)] = self._state((group, key))
        self._shown = dict(self._loaded)
        self.esp_check.blockSignals(True)
        self.esp_check.setChecked(
            all(get_option(groups, g, k) == v for (g, k), v in ESP_FIELDS.items())
        )
        self.esp_check.blockSignals(False)
        self._loaded_esp = self.esp_check.isChecked()
        self.refresh_preview()

    def _state(self, field):
        """The value a control stands for; '' leaves the keyword out."""
        widget, kind, choices = self.widgets[field]
        if kind == "check":
            return ".TRUE." if widget.isChecked() else ""
        if kind == "value":
            return choices if widget.isChecked() else ""
        return widget.currentData()

    def _basis_changed(self):
        """Fit the other $BASIS controls to the new set, but not one just picked."""
        gbasis = self._state(("BASIS", "GBASIS"))
        defaults = {}
        if gbasis != self._loaded[("BASIS", "GBASIS")]:
            defaults = basis_defaults(gbasis)
        for field, (widget, kind, _choices) in self.widgets.items():
            if field[0] != "BASIS" or field[1] == "GBASIS":
                continue
            if self._state(field) != self._shown[field]:
                continue
            value = defaults.get(field, self._loaded[field])
            widget.blockSignals(True)
            if kind == "check":
                widget.setChecked(bool(value))
            else:
                widget.setCurrentIndex(widget.findData(value))
            widget.blockSignals(False)
            self._shown[field] = value

    def _changed_values(self):
        """Only the controls that no longer show what was loaded."""
        values = {
            field: self._state(field)
            for field in self.widgets
            if self._state(field) != self._loaded[field]
        }
        if self.esp_check.isChecked() != self._loaded_esp:
            for field, value in ESP_FIELDS.items():
                values[field] = value if self.esp_check.isChecked() else ""
        return values

    def get_groups(self):
        """The option groups as text, with what the chosen settings require."""
        values = self._changed_values()
        before = get_option(self._groups, "BASIS", "GBASIS")
        groups = apply_fields(self._groups, values)
        after = get_option(groups, "BASIS", "GBASIS")
        if needs_spherical(before) and not needs_spherical(after):
            groups = set_option(groups, "CONTRL", "ISPHER", None)
        # An untouched input may read its own $HESS, so nothing is added to it.
        if values:
            groups = normalize_for_builder(groups)
        return format_groups(groups) + "\n"

    def refresh_preview(self):
        self.preview.setPlainText(self.get_groups())
