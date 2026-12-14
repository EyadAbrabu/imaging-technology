"""Eyad Wael Mohamed Saad — Imaging Technology. Adapter for SRH ImageViewer v2; algorithms live in algorithms.py."""
from pathlib import Path
import numpy as np
import imageio.v3 as iio
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QComboBox,
                             QDoubleSpinBox, QStackedWidget, QPushButton, QMessageBox)
from modules.i_image_module import IImageModule
from modules.eyad_saad.algorithms import process


SPECS = {
    'Gamma correction': ('Brighten shadows with gamma below 1. Above 1 darkens. Color may shift.',
                         [('gamma', 'Gamma', 0.1, 3, 0.7, 0.1)]),
    'Contrast stretching': ('Map selected input percentiles to black and white. Extreme values are clipped.',
                            [('low', 'Lower percentile', 0, 49, 1, 1),
                             ('high', 'Upper percentile', 51, 100, 99, 1)]),
    'Gaussian smoothing': ('Average nearby pixels with Gaussian weights. Reduces noise but blurs detail.',
                           [('sigma', 'Sigma (pixels)', 0.1, 5, 1, 0.1)]),
    'Median denoising': ('Replace each pixel by the neighborhood median. Best for salt-and-pepper noise.',
                         [('size', 'Window size (3, 5 or 7)', 3, 7, 3, 2)]),
    'Unsharp masking': ('Boost the difference from a blurred image. Strong settings amplify noise and halos.',
                        [('sigma', 'Blur sigma (pixels)', 0.1, 5, 1, 0.1),
                         ('amount', 'Sharpening amount', 0, 3, 0.8, 0.1)])
}


class Controls(QWidget):
    def __init__(self, manager, parent=None):
        super().__init__(parent)
        self.manager = manager
        layout = QVBoxLayout(self)
        title = QLabel('Imaging Technology')
        title.setStyleSheet('font-size: 18px; font-weight: bold;')
        layout.addWidget(title)
        layout.addWidget(QLabel('Eyad Wael Mohamed Saad'))
        subtitle = QLabel('NumPy photo enhancement | Shalaby demonstration')
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)
        self.selector = QComboBox()
        self.selector.addItems(SPECS)
        layout.addWidget(self.selector)
        self.stack = QStackedWidget()
        self.inputs = {}
        for operation, (description, specs) in SPECS.items():
            panel = QWidget()
            form = QVBoxLayout(panel)
            explanation = QLabel(description)
            explanation.setWordWrap(True)
            form.addWidget(explanation)
            self.inputs[operation] = {}
            for key, label, minimum, maximum, default, step in specs:
                form.addWidget(QLabel(label))
                if key == 'size':
                    control = QComboBox()
                    control.addItems(['3', '5', '7'])
                else:
                    control = QDoubleSpinBox()
                    control.setRange(minimum, maximum)
                    control.setSingleStep(step)
                    control.setValue(default)
                form.addWidget(control)
                self.inputs[operation][key] = control
            form.addStretch()
            self.stack.addWidget(panel)
        layout.addWidget(self.stack)
        self.selector.currentIndexChanged.connect(self.stack.setCurrentIndex)
        button = QPushButton('Apply to original image')
        button.clicked.connect(self.apply)
        layout.addWidget(button)
        hint = QLabel('Each operation starts from the loaded original. Load a demo input to compare its restoration.')
        hint.setWordWrap(True)
        layout.addWidget(hint)
        layout.addStretch()

    def apply(self):
        if self.manager is None:
            return
        operation = self.selector.currentText()
        params = {'operation': operation}
        for key, control in self.inputs[operation].items():
            params[key] = int(control.currentText()) if key == 'size' else control.value()
        self.manager.apply_processing_to_current_image(params)


class ImagingTechnologyModule(IImageModule):
    def get_name(self):
        return 'Imaging Technology'

    def get_supported_formats(self):
        return ['png', 'jpg', 'jpeg', 'bmp', 'tif', 'tiff']

    def create_control_widget(self, parent=None, module_manager=None):
        # The host deletes controls on module switching; always return a fresh widget.
        return Controls(module_manager, parent)

    def load_image(self, file_path):
        try:
            image = iio.imread(file_path)
            # Validate supported layout, dtype and value range without changing data.
            process(image, 'Gamma correction', gamma=1)
            limits = (0, int(np.iinfo(image.dtype).max)) if image.dtype.kind == 'u' else (0, 1)
            return True, image, {'name': Path(file_path).name, 'contrast_limits': limits}, None
        except Exception as exc:
            QMessageBox.warning(None, 'Cannot load image', str(exc))
            return False, None, {}, None

    def process_image(self, image_data, metadata, params=None):
        params = dict(params or {})
        operation = params.pop('operation', 'Gamma correction')
        return process(image_data, operation, **params)
