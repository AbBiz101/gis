import sys
import time
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLabel

# ---------------------------------------------------------
# THREAD 2: WORKER THREAD (Handles heavy/long background tasks)
# ---------------------------------------------------------
class CounterWorker(QThread):
    # Signals are used to send data safely from this thread back to the Main Thread
    progress_signal = pyqtSignal(int)
    finished_signal = pyqtSignal()

    def run(self):
        """This method executes off the main thread when worker.start() is called."""
        for i in range(1, 6):
            time.sleep(1)  # Simulates heavy work or long processing
            self.progress_signal.emit(i)  # Send the current number to the main thread
        
        self.finished_signal.emit()  # Signal that the work is completed


# ---------------------------------------------------------
# THREAD 1: MAIN GUI THREAD (Handles user input & UI rendering)
# ---------------------------------------------------------
class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Simple Multi-Threaded App")
        self.resize(300, 150)

        # Setup layout and widgets
        layout = QVBoxLayout()
        self.label = QLabel("Click 'Start' to begin background task", self)
        self.button = QPushButton("Start Task", self)
        
        layout.addWidget(self.label)
        layout.addWidget(self.button)
        self.setLayout(layout)

        # Connect button click to trigger the worker thread
        self.button.clicked.connect(self.start_background_task)

    def start_background_task(self):
        # 1. Disable button so user can't click it multiple times
        self.button.setEnabled(False)
        self.label.setText("Task started...")

        # 2. Instantiate the worker thread
        self.worker = CounterWorker()

        # 3. Connect thread signals to methods (slots) in the main thread
        self.worker.progress_signal.connect(self.update_label)
        self.worker.finished_signal.connect(self.task_completed)
        self.worker.finished.connect(self.worker.deleteLater)  # Clean up thread memory when done

        # 4. Start execution on the new thread
        self.worker.start()

    def update_label(self, count):
        """Slot: Updates the label text when a progress signal is received."""
        self.label.setText(f"Worker counting: {count}")

    def task_completed(self):
        """Slot: Re-enables the button when the task completes."""
        self.label.setText("Task finished successfully!")
        self.button.setEnabled(True)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())