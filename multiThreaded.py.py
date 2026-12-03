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






def append_node(self, new_node):
    self.tail.next = new_node
    self.tail = new_node

def prepend_node(self, new_node):
    new_node.next = self.head.next
    self.head.next = new_node
    if self.head is self.tail:
        # List was empty
        self.tail = new_node

def insert_node_after(self, current_node, new_node):
    if current_node == None:
        # Special case for prepending
        self.prepend_node(new_node)
    elif current_node is self.tail:
        self.append_node(new_node)
    else:
        new_node.next = current_node.next
        current_node.next = new_node

def remove(self, item_to_remove):
    # Traverse to the node with data equal to item_to_remove, keeping track
    # of the previous node in the process
    previous = self.head
    current = self.head.next
    while current != None:
        if current.data == item_to_remove:
            self.remove_node_after(previous)
            return True
        previous = current
        current = current.next
    return False

def remove_node_after(self, current_node):
    if current_node != None and current_node.next != None:
        node_to_remove = current_node.next
        node_after_node_to_remove = node_to_remove.next
        current_node.next = node_after_node_to_remove
        if node_after_node_to_remove == None:
            # Removed tail
            self.tail = current_node

def search(self, data_value):
    # self.head is a dummy node, so start the search at self.head.next
    current_node = self.head.next
    while current_node != None:
        if current_node.data == data_value:
            return current_node
        current_node = current_node.next
    return None







def append_node(self, new_node):
    self.tail.next = new_node
    new_node.previous = self.tail
    self.tail = new_node

def prepend_node(self, new_node):
    new_node.next = self.head.next
    new_node.previous = self.head
    
    if self.head.next != None:
        self.head.next.previous = new_node
    else:
        self.tail = new_node
    
    self.head.next = new_node

def insert_node_after(self, current_node, new_node):
    if current_node == None:
        # Special case for prepending
        self.prepend_node(new_node)
    elif current_node == self.tail:
        self.append_node(new_node)
    else:
        successor = current_node.next
        new_node.next = successor
        new_node.previous = current_node
        current_node.next = new_node
        successor.previous = new_node

# Returns True if the item is found and removed, False if the item is not
# found
def remove(self, item_to_remove):
    node_to_remove = self.search(item_to_remove)
    if node_to_remove != None:
        self.remove_node(node_to_remove)
        return True
    return False # not found

def remove_node(self, current_node):
    successor = current_node.next
    predecessor = current_node.previous
    
    # If preconditions are met, predecessor is always not None
    predecessor.next = successor
    
    if successor != None:
        successor.previous = predecessor
    if current_node is self.tail:
        self.tail = predecessor

# Returns the first node in the list with the specified data value, or
# None if no such node exists
def search(self, data_value):
    # head is the dummy node, so start search at head.next
    current_node = self.head.next
    while current_node != None:
        # Compare the node's data with data_value
        if current_node.data == data_value:
            return current_node
        # Advance to next node
        current_node = current_node.next
    # Not found
    return None