import sys
import tempfile
from pathlib import Path

from PySide6.QtWidgets import QApplication

from netguard.gui import NetGuardWindow, main


def smoke_test():
    app = QApplication([])
    with tempfile.TemporaryDirectory() as folder:
        window = NetGuardWindow(Path(folder), start=False)
        window.show()
        for index in range(len(window.pages)):
            window.show_page(index)
            app.processEvents()
        window.close()


if __name__ == "__main__":
    if "--smoke-test" in sys.argv:
        smoke_test()
    else:
        sys.exit(main())
