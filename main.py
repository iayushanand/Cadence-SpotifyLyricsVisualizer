import sys
from PySide6.QtWidgets import QApplication
from ui import CadenceWindow

def main():
    app = QApplication(sys.argv)

    window = CadenceWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()