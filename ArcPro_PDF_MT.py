import os
import sys
import arcpy
from PyQt5.QtGui import QIcon
from PyQt5 import QtWidgets, uic, QtCore
from PyQt5.QtCore import QThread, pyqtSignal

# Dynamic Base Directory for standalone execution and PyInstaller support
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
    APP_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    APP_DIR = BASE_DIR

UI_FILE = os.path.join(BASE_DIR, "untitled.ui")

# Load dynamic UI
Ui_Dialog, QtBaseClass = uic.loadUiType(UI_FILE)


class ExportWorker(QThread):
    """Worker thread dedicated to executing ArcPy operations off the main GUI thread."""
    status_signal = pyqtSignal(str)
    progress_signal = pyqtSignal(int)
    finished_signal = pyqtSignal(str)
    error_signal = pyqtSignal(str)

    def __init__(self, aprx_path, layout_name, text_element_name, user_text, date_val, check_val, output_pdf):
        super().__init__()
        self.aprx_path = aprx_path
        self.layout_name = layout_name
        self.text_element_name = text_element_name
        self.user_text = user_text
        self.date_val = date_val
        self.check_val = check_val
        self.output_pdf = output_pdf

    def run(self):
        """Executes the heavy ArcPy geoprocessing tasks."""
        try:
            self.status_signal.emit("Connecting to ArcGIS Pro Project...")
            self.progress_signal.emit(5)

            # 1. Open Project
            if str(self.aprx_path).upper() == "CURRENT":
                aprx = arcpy.mp.ArcGISProject("CURRENT")
            else:
                if not os.path.exists(self.aprx_path):
                    raise FileNotFoundError(f"APRX file not found at: {self.aprx_path}")
                aprx = arcpy.mp.ArcGISProject(self.aprx_path)
            self.progress_signal.emit(10)
            
            # 2. Locate Layout
            self.status_signal.emit(f"Locating layout: '{self.layout_name}'...")
            layouts = aprx.listLayouts(self.layout_name)
            if not layouts:
                available_layouts = [l.name for l in aprx.listLayouts()]
                raise ValueError(f"Layout '{self.layout_name}' not found. Available: {available_layouts}")
            layout = layouts[0]
            self.progress_signal.emit(20)

            # 3. Locate Text Element
            self.status_signal.emit(f"Finding text element: '{self.text_element_name}'...")
            text_elements = layout.listElements("TEXT_ELEMENT", self.text_element_name)
            if not text_elements:
                available_text_elements = [e.name for e in layout.listElements("TEXT_ELEMENT")]
                raise ValueError(f"Text element '{self.text_element_name}' not found on layout.")
            text_elem = text_elements[0]
            self.progress_signal.emit(40)

            # 4. Update Element Text
            self.status_signal.emit("Updating layout text...")
            combined_text = f"{self.user_text}\nDate: {self.date_val}\nActive: {self.check_val}"
            text_elem.text = combined_text
            self.progress_signal.emit(60)

            # 5. Export to PDF
            self.status_signal.emit("Exporting layout to PDF...")
            layout.exportToPDF(self.output_pdf)
            self.progress_signal.emit(80)

            # Cleanup COM reference
            if str(self.aprx_path).upper() != "CURRENT":
                del aprx

            self.status_signal.emit("Export completed successfully!")
            self.progress_signal.emit(100)
            self.finished_signal.emit(self.output_pdf)

        except Exception as e:
            self.error_signal.emit(str(e))


class CustomDialog(QtBaseClass, Ui_Dialog):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        # Set the window and taskbar icon
        icon_path = os.path.join(BASE_DIR, "icon.png")
        self.setWindowIcon(QIcon(icon_path))

        # Fix window dimensions and disable resizing/maximize buttons
        self.setFixedSize(self.size())
        self.setWindowFlags(self.windowFlags() & ~QtCore.Qt.WindowMaximizeButtonHint & ~QtCore.Qt.WindowContextHelpButtonHint)

        # Disconnect standard accepted behavior to prevent window auto-closing
        self.buttonBox.accepted.disconnect()
        self.buttonBox.accepted.connect(self.start_processing)
        self.buttonBox.rejected.connect(self.reject)

        # Configure status label styling
        if hasattr(self, 'statusLabel'):
            self.statusLabel.setWordWrap(True)
            self.statusLabel.setAlignment(QtCore.Qt.AlignCenter)

        self.worker = None

    def update_status(self, message):
        """Thread-safe UI status update slot."""
        print(f"[STATUS] {message}")
        if hasattr(self, 'statusLabel'):
            self.statusLabel.setText(message)

    def update_progress(self, value):
        """Thread-safe UI progress bar update slot."""
        if hasattr(self, 'progressBar'):
            self.progressBar.setValue(value)

    def get_values(self):
        """Retrieve inputs from UI widgets."""
        return {
            "date": self.dateEdit.date().toString("yyyy-MM-dd"),
            "checkbox_state": self.checkBox.isChecked(),
            "text": self.lineEdit.text().strip()
        }

    def start_processing(self):
        ui_vals = self.get_values()

        if not ui_vals["text"]:
            self.update_status("Warning: Please enter text before exporting.")
            return

        # Disable OK button during asynchronous execution
        ok_button = self.buttonBox.button(QtWidgets.QDialogButtonBox.Ok)
        ok_button.setEnabled(False)

        # Configuration Paths
        APRX_PATH = os.path.join(APP_DIR, "MyProject9", "MyProject9.aprx")
        LAYOUT_NAME = "Layout"
        TEXT_ELEMENT_NAME = "TitleText"
        OUTPUT_PDF = os.path.join(APP_DIR, "Output_Layout.pdf")

        # Instantiate background thread worker
        self.worker = ExportWorker(
            aprx_path=APRX_PATH,
            layout_name=LAYOUT_NAME,
            text_element_name=TEXT_ELEMENT_NAME,
            user_text=ui_vals["text"],
            date_val=ui_vals["date"],
            check_val=ui_vals["checkbox_state"],
            output_pdf=OUTPUT_PDF
        )

        # Connect thread signals to main GUI slots
        self.worker.status_signal.connect(self.update_status)
        self.worker.progress_signal.connect(self.update_progress)
        self.worker.finished_signal.connect(self.on_export_success)
        self.worker.error_signal.connect(self.on_export_error)

        # Ensure proper thread cleanup upon completion
        self.worker.finished.connect(self.worker.deleteLater)

        # Start execution off the main thread
        self.worker.start()

    def on_export_success(self, pdf_path):
        """Slot called when worker thread successfully finishes export."""
        ok_button = self.buttonBox.button(QtWidgets.QDialogButtonBox.Ok)
        ok_button.setEnabled(True)

    def on_export_error(self, error_message):
        """Slot called when worker thread encounters an exception."""
        self.update_status(f"Error: {error_message}")
        ok_button = self.buttonBox.button(QtWidgets.QDialogButtonBox.Ok)
        ok_button.setEnabled(True)


if __name__ == "__main__":
    app = QtWidgets.QApplication.instance()
    if not app:
        app = QtWidgets.QApplication(sys.argv)

    dialog = CustomDialog()
    dialog.show()

    sys.exit(app.exec_())