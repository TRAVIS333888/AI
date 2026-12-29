import sys, os, random, subprocess
from pathlib import Path
from PySide6.QtCore import Qt, QTimer, QRect
from PySide6.QtGui import QPixmap, QAction, QPainter, QCursor
from PySide6.QtWidgets import QApplication, QWidget, QMenu, QMessageBox

APP_NAME = "Desktop Puppy"
BASE = Path(__file__).resolve().parent
ASSET = BASE / "assets" / "puppy_sheet.png"

class Puppy(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, False)
        self.sheet = QPixmap(str(ASSET))
        self.cell = self.sheet.width() // 3
        self.size = 190
        self.resize(self.size, self.size)
        self.frame = 0
        self.mode = "walk"
        self.direction = 1
        self.action_until = 0
        self.tick = 0
        self.food_count = 3
        self.topmost = True
        screen = QApplication.primaryScreen().availableGeometry()
        self.screen_rect = screen
        self.move(screen.left() + 80, screen.bottom() - self.size + 2)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_pet)
        self.timer.start(110)
        self.drag_offset = None
        self.menu = self.make_menu()

    def make_menu(self):
        menu = QMenu()
        pet = menu.addAction("🐾 抚摸小狗")
        pet.triggered.connect(lambda: self.play_action(5, 18, "happy"))
        feed = menu.addAction("🍖 喂食")
        feed.triggered.connect(self.feed)
        sleep = menu.addAction("💤 睡觉 / 起床")
        sleep.triggered.connect(self.toggle_sleep)
        menu.addSeparator()
        top = menu.addAction("✓ 始终置顶")
        top.setCheckable(True); top.setChecked(True)
        top.triggered.connect(self.toggle_topmost)
        start = menu.addAction("开机自动启动")
        start.setCheckable(True); start.setChecked(self.startup_enabled())
        start.triggered.connect(self.toggle_startup)
        menu.addSeparator()
        quit_action = menu.addAction("退出小狗")
        quit_action.triggered.connect(QApplication.quit)
        return menu

    def startup_path(self):
        return Path(os.environ.get("APPDATA", str(Path.home()))) / "Microsoft/Windows/Start Menu/Programs/Startup" / "DesktopPuppy.vbs"

    def startup_enabled(self):
        return self.startup_path().exists()

    def toggle_startup(self, checked):
        path = self.startup_path()
        try:
            if checked:
                path.parent.mkdir(parents=True, exist_ok=True)
                target = Path(sys.executable)
                if getattr(sys, "frozen", False):
                    command = f'"{target}"'
                else:
                    pythonw = target.with_name("pythonw.exe")
                    if not pythonw.exists(): pythonw = target
                    command = f'"{pythonw}" "{Path(__file__).resolve()}"'
                vbs = 'Set WshShell = CreateObject("WScript.Shell")\nWshShell.Run ' + '"' + command.replace('"','""') + '", 0, False\n'
                path.write_text(vbs, encoding="utf-8")
            else:
                if path.exists(): path.unlink()
        except Exception as exc:
            QMessageBox.warning(self, "启动设置失败", str(exc))

    def toggle_topmost(self, checked):
        self.topmost = checked
        pos = self.pos()
        self.setWindowFlag(Qt.WindowStaysOnTopHint, checked)
        self.show(); self.move(pos)

    def feed(self):
        if self.food_count <= 0:
            QMessageBox.information(self, "小狗", "小狗吃饱啦！过一会儿再喂吧。")
            self.food_count = 3
            return
        self.food_count -= 1
        self.play_action(6, 24, "eat")

    def toggle_sleep(self):
        if self.mode == "sleep":
            self.mode = "idle"
            self.action_until = self.tick + 20
        else:
            self.mode = "sleep"
            self.action_until = 10**9
            self.frame = 7
            self.update()

    def play_action(self, frame, duration, mode):
        self.frame = frame
        self.mode = mode
        self.action_until = self.tick + duration
        self.update()

    def update_pet(self):
        self.tick += 1
        if self.mode == "sleep":
            self.frame = 7
        elif self.tick < self.action_until:
            if self.mode == "eat": self.frame = 6
            elif self.mode == "happy": self.frame = 4 if self.tick % 5 < 3 else 5
        else:
            if self.mode != "walk": self.mode = "walk"
            self.frame = 0 if (self.tick // 4) % 2 == 0 else 1
            x = self.x() + self.direction * 2
            left = self.screen_rect.left()
            right = self.screen_rect.right() - self.width()
            if x >= right: self.direction = -1
            if x <= left: self.direction = 1
            self.move(max(left, min(right, x)), self.screen_rect.bottom() - self.height() + 2)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
        col, row = self.frame % 3, self.frame // 3
        source = QRect(col * self.cell, row * self.cell, self.cell, self.cell)
        target = QRect(0, 0, self.width(), self.height())
        if self.direction < 0 and self.mode == "walk":
            painter.translate(self.width(), 0); painter.scale(-1, 1)
        painter.drawPixmap(target, self.sheet, source)

    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            self.menu.exec(QCursor.pos())
        elif event.button() == Qt.LeftButton:
            self.drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            if self.mode not in ("sleep", "eat"):
                self.play_action(5, 16, "happy")

    def mouseMoveEvent(self, event):
        if self.drag_offset is not None and event.buttons() & Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_offset)

    def mouseReleaseEvent(self, event):
        self.drag_offset = None

    def mouseDoubleClickEvent(self, event):
        self.toggle_sleep()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)
    puppy = Puppy()
    puppy.show()
    sys.exit(app.exec())
