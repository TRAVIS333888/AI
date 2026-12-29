import os, sys, math, random
from pathlib import Path
from PySide6.QtCore import Qt, QTimer, QRect, QPoint, QPointF
from PySide6.QtGui import QPixmap, QAction, QPainter, QCursor, QPen, QBrush, QColor, QFont
from PySide6.QtWidgets import QApplication, QWidget, QMenu, QMessageBox, QToolTip

APP_NAME = "Desktop Puppy V3"

def resource_path(relative):
    root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return root / relative

class Puppy(QWidget):
    TICK_MS = 30
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setMouseTracking(True)
        self.sheet = QPixmap(str(resource_path("assets/puppy_sheet.png")))
        if self.sheet.isNull():
            QMessageBox.critical(None, APP_NAME, "找不到 assets/puppy_sheet.png")
            raise RuntimeError("Missing puppy sprite sheet")
        self.cols = self.rows = 3
        self.cell_w, self.cell_h = self.sheet.width() // 3, self.sheet.height() // 3
        self.pet_size = 174
        self.resize(self.pet_size, self.pet_size)
        self.frame = 0; self.mode = "walk"; self.direction = 1
        self.velocity = QPointF(1.5, 0); self.drag_offset = None
        self.last_mouse = None; self.last_mouse_time = 0; self.tick = 0
        self.action_until = 0; self.cling_until = 0; self.cling_side = "right"
        self.cling_style = "sticky"; self.food_count = 4; self.topmost = True
        self.gravity = .52; self.bounce = .68; self.ball = None; self.ball_velocity = QPointF(0,0)
        self.bone = False; self.tugging = False; self.tug_origin = None
        self.hidden_until = 0; self.peek_side = "right"; self.hunger = 0
        self.screen_rect = QApplication.primaryScreen().availableGeometry()
        self.move(self.screen_rect.left()+100, self.screen_rect.bottom()-self.height()+1)
        self.menu = self.make_menu()
        self.timer = QTimer(self); self.timer.timeout.connect(self.update_pet); self.timer.start(self.TICK_MS)

    def current_screen_rect(self):
        center = self.frameGeometry().center()
        for screen in QApplication.screens():
            if screen.availableGeometry().contains(center): return screen.availableGeometry()
        return QApplication.primaryScreen().availableGeometry()

    def make_menu(self):
        m=QMenu(self)
        m.addAction("🎾 扔球和追球", self.play_ball)
        m.addAction("🦴 抢骨头 / 拔河", self.play_tug)
        m.addAction("👀 躲猫猫", self.hide_and_peek)
        m.addAction("😵 假装死亡", self.play_dead)
        m.addAction("🙃 倒挂睡觉", self.upside_sleep)
        m.addAction("🦘 跳跃障碍", self.jump)
        m.addAction("🐾 追逐鼠标", self.chase_mouse)
        m.addAction("✨ 随机恶作剧", self.random_prank)
        m.addSeparator()
        m.addAction("🍖 喂小狗", self.feed)
        m.addAction("💤 睡觉 / 起床", self.toggle_sleep)
        m.addAction("💗 摸摸头", lambda:self.play_action("happy",55))
        m.addSeparator()
        self.top_action=QAction("始终置顶",self,checkable=True); self.top_action.setChecked(True); self.top_action.triggered.connect(self.toggle_topmost); m.addAction(self.top_action)
        self.start_action=QAction("开机自动启动",self,checkable=True); self.start_action.setChecked(self.startup_enabled()); self.start_action.triggered.connect(self.toggle_startup); m.addAction(self.start_action)
        m.addSeparator(); m.addAction("退出小狗",QApplication.quit)
        return m

    def startup_path(self):
        return Path(os.environ.get("APPDATA",str(Path.home()))) / "Microsoft/Windows/Start Menu/Programs/Startup" / "DesktopPuppy.vbs"
    def startup_enabled(self): return self.startup_path().exists()
    def toggle_startup(self, checked):
        p=self.startup_path()
        try:
            if checked:
                p.parent.mkdir(parents=True,exist_ok=True); exe=Path(sys.executable)
                if getattr(sys,"frozen",False): cmd=f'"{exe}"'
                else:
                    py=exe.with_name("pythonw.exe"); py=py if py.exists() else exe
                    cmd=f'"{py}" "{Path(__file__).resolve()}"'
                p.write_text('Set WshShell = CreateObject("WScript.Shell")\nWshShell.Run "'+cmd.replace('"','""')+'", 0, False\n',encoding="utf-8")
            elif p.exists(): p.unlink()
        except Exception as e: QMessageBox.warning(self,"启动设置失败",str(e))
    def toggle_topmost(self,checked):
        pos=self.pos(); self.setWindowFlag(Qt.WindowStaysOnTopHint,checked); self.show(); self.move(pos); self.topmost=checked
    def feed(self):
        if self.food_count<=0: self.food_count=4
        self.food_count-=1; self.play_action("eat",55); self.say("嗯嗯！好吃！")
    def say(self,msg): QToolTip.showText(QCursor.pos(),msg,self, self.rect(),1200)
    def play_action(self,mode,duration=55):
        self.mode=mode; self.action_until=self.tick+duration; self.update()
    def play_ball(self):
        self.ball=QPointF(self.x()+self.width()*.5,self.y()+self.height()*.5)
        self.ball_velocity=QPointF(random.choice([-7,7]),-7); self.mode="fetch"; self.action_until=self.tick+240; self.say("接好球！")
    def play_tug(self): self.bone=True; self.tugging=True; self.play_action("tug",150); self.say("来拔河呀！按住我拖动试试！")
    def hide_and_peek(self):
        self.mode="hide"; self.hidden_until=self.tick+70; r=self.current_screen_rect(); self.peek_side=random.choice(["left","right"])
        self.move(r.left()-self.width()+42 if self.peek_side=="left" else r.right()-42,self.y()); self.say("嘿嘿，找到我了吗？")
    def play_dead(self): self.mode="dead"; self.action_until=self.tick+100; self.say("……我是一块小地毯。")
    def upside_sleep(self): self.mode="upside"; self.action_until=self.tick+160; self.say("倒着睡也很舒服 Zzz")
    def jump(self): self.mode="flying"; self.velocity=QPointF(self.direction*3,-12); self.action_until=self.tick+100
    def chase_mouse(self): self.mode="chase"; self.action_until=self.tick+160; self.say("抓不到我吧！")
    def random_prank(self):
        fn=random.choice([self.play_dead,self.upside_sleep,self.hide_and_peek,self.jump,self.play_ball,self.play_tug]); fn()
    def toggle_sleep(self):
        if self.mode in ("sleep","upside"): self.mode="idle"; self.action_until=self.tick+40
        else: self.mode="sleep"; self.velocity=QPointF(0,0)
        self.update()
    def begin_flight(self,vx,vy):
        self.mode="flying"; self.velocity=QPointF(max(-18,min(18,vx)),max(-18,min(18,vy))); self.action_until=self.tick+240
    def start_cling(self,side):
        self.mode="cling"; self.cling_side=side; self.cling_style=random.choice(["sticky","spiderman","bounce"])
        self.cling_until=self.tick+random.randint(65,145); self.velocity=QPointF(0,0); r=self.current_screen_rect()
        if side=="left": self.move(r.left()-self.width()//2,self.y())
        elif side=="right": self.move(r.right()-self.width()//2,self.y())
        elif side=="top": self.move(self.x(),r.top()-self.height()//2)
        else: self.move(self.x(),r.bottom()-self.height()//2)
    def update_ball(self):
        if self.ball is None:return
        self.ball += self.ball_velocity; self.ball_velocity.setY(self.ball_velocity.y()+.38)
        r=self.current_screen_rect()
        if self.ball.y()>r.bottom()-18: self.ball.setY(r.bottom()-18); self.ball_velocity.setY(-abs(self.ball_velocity.y())*.65); self.ball_velocity.setX(self.ball_velocity.x()*.94)
        if self.ball.x()<r.left()+10 or self.ball.x()>r.right()-10: self.ball_velocity.setX(-self.ball_velocity.x()*.8)
        if self.mode=="fetch":
            target=self.ball.x()-self.width()/2; self.move(int(self.x()+max(-4,min(4,target-self.x()))),self.y())
            if abs(target-self.x())<18 and abs(self.ball.y()-(self.y()+self.height()*.7))<65:
                self.ball=None; self.mode="happy"; self.action_until=self.tick+55; self.say("我接住啦！")
        if self.tick%2==0:self.update()
    def update_pet(self):
        self.tick+=1
        if self.ball is not None:self.update_ball()
        if self.mode=="grabbed": self.update(); return
        if self.mode=="sleep": self.frame=7; self.update(); return
        if self.mode=="upside": self.frame=7; self.update();
        if self.mode=="dead":
            self.frame=8
            if self.tick>=self.action_until:self.mode="idle"; self.action_until=self.tick+30
            self.update(); return
        if self.mode=="hide":
            self.frame=3
            if self.tick>=self.hidden_until:
                r=self.current_screen_rect(); self.move(r.left()+12 if self.peek_side=="left" else r.right()-self.width()-12,self.y()); self.mode="happy"; self.action_until=self.tick+45
            self.update(); return
        if self.mode=="cling":
            self.frame=3 if self.tick%10<6 else 4
            if self.tick>=self.cling_until:
                if self.cling_style=="bounce":
                    self.velocity=QPointF(5 if self.cling_side=="left" else -5,-5); self.mode="flying"
                else:self.mode="idle"; self.action_until=self.tick+35
            self.update(); return
        if self.mode=="flying":
            self.frame=1 if self.tick%6<3 else 2; r=self.current_screen_rect(); x=self.x()+self.velocity.x(); y=self.y()+self.velocity.y(); self.velocity.setY(self.velocity.y()+self.gravity); hit=None
            if x<=r.left():x=r.left();hit="left"
            elif x+self.width()>=r.right():x=r.right()-self.width();hit="right"
            if y<=r.top():y=r.top();hit=hit or "top"
            elif y+self.height()>=r.bottom():
                y=r.bottom()-self.height()
                if abs(self.velocity.y())>3:self.velocity.setY(-abs(self.velocity.y())*self.bounce);self.velocity.setX(self.velocity.x()*.88)
                else:self.velocity.setY(0);self.velocity.setX(self.velocity.x()*.82)
            if hit and (abs(self.velocity.x())>4 or abs(self.velocity.y())>4) and random.random()<.58:self.move(int(x),int(y));self.start_cling(hit);self.update();return
            self.move(int(x),int(y))
            if self.tick>=self.action_until and self.y()+self.height()>=r.bottom()-3:self.mode="idle"
            self.update();return
        if self.mode in ("eat","happy","tug") and self.tick<self.action_until:
            self.frame=6 if self.mode=="eat" else (4 if self.tick%8<4 else 5); self.update(); return
        if self.mode=="chase" and self.tick<self.action_until:
            p=QCursor.pos(); tx=p.x()-self.width()//2; ty=p.y()-self.height()//2
            self.move(int(self.x()+max(-3,min(3,tx-self.x()))),int(self.y()+max(-3,min(3,ty-self.y())))); self.frame=0 if self.tick%8<4 else 1; self.update();return
        if self.mode=="idle":
            self.frame=3 if self.tick%24<18 else 4
            if self.tick>=self.action_until:self.mode="walk"
            self.update();return
        r=self.current_screen_rect(); self.frame=0 if (self.tick//5)%2==0 else 1
        x=self.x()+self.direction*1.35; floor=r.bottom()-self.height()
        if x<=r.left():x=r.left();self.direction=1
        elif x>=r.right()-self.width():x=r.right()-self.width();self.direction=-1
        self.move(int(x),floor)
        if random.random()<.0015:self.random_prank()
        self.update()
    def paintEvent(self,event):
        p=QPainter(self);p.setRenderHint(QPainter.SmoothPixmapTransform,True)
        frame=self.frame%9; source=QRect((frame%3)*self.cell_w,(frame//3)*self.cell_h,self.cell_w,self.cell_h)
        p.save()
        if self.mode=="flying":
            p.translate(self.width()/2,self.height()/2);p.rotate(max(-32,min(32,-self.velocity.x()*2.2)));p.translate(-self.width()/2,-self.height()/2)
        elif self.mode=="grabbed":
            p.translate(self.width()/2,self.height()/2);p.rotate(-9 if self.tick%8<4 else 9);p.translate(-self.width()/2,-self.height()/2)
        elif self.mode=="upside":
            p.translate(self.width()/2,self.height()/2);p.rotate(180);p.translate(-self.width()/2,-self.height()/2)
        elif self.mode=="cling" and self.cling_side in ("left","right"):
            p.translate(self.width()/2,self.height()/2);p.rotate(90 if self.cling_side=="right" else -90);p.translate(-self.width()/2,-self.height()/2)
        if self.direction<0 and self.mode in ("walk","idle","chase"):
            p.translate(self.width(),0);p.scale(-1,1)
        p.drawPixmap(QRect(0,0,self.width(),self.height()),self.sheet,source);p.restore()
        # simple playful toy overlays
        if self.ball is not None:
            p.setPen(QPen(QColor("#b87932"),2));p.setBrush(QBrush(QColor("#f0a83a")));p.drawEllipse(int(self.ball.x()-9-self.x()),int(self.ball.y()-9-self.y()),18,18)
            p.setPen(QPen(QColor("#fff1c8"),2));p.drawLine(int(self.ball.x()-5-self.x()),int(self.ball.y()-self.y()),int(self.ball.x()+5-self.x()),int(self.ball.y()-self.y()))
        if self.bone:
            p.setPen(Qt.NoPen);p.setBrush(QBrush(QColor("#fff1d8")));p.drawRoundedRect(self.width()-42,18,28,12,5,5);p.drawEllipse(self.width()-47,14,12,12);p.drawEllipse(self.width()-47,22,12,12);p.drawEllipse(self.width()-21,14,12,12);p.drawEllipse(self.width()-21,22,12,12)
            if self.mode!="tug" and self.tick%120==0:self.bone=False
    def mousePressEvent(self,e):
        if e.button()==Qt.RightButton:self.menu.exec(QCursor.pos());return
        if e.button()==Qt.LeftButton:
            self.drag_offset=e.globalPosition().toPoint()-self.frameGeometry().topLeft();self.last_mouse=e.globalPosition().toPoint();self.last_mouse_time=self.tick;self.velocity=QPointF(0,0);self.mode="grabbed";self.frame=4;self.update()
    def mouseMoveEvent(self,e):
        if self.drag_offset is not None and e.buttons()&Qt.LeftButton:
            now=e.globalPosition().toPoint();dt=max(1,self.tick-self.last_mouse_time);delta=now-self.last_mouse;self.velocity=QPointF(delta.x()/dt,delta.y()/dt);self.move(now-self.drag_offset);self.last_mouse=now;self.last_mouse_time=self.tick;self.update()
    def mouseReleaseEvent(self,e):
        if e.button()==Qt.LeftButton and self.drag_offset is not None:
            self.drag_offset=None;speed=math.hypot(self.velocity.x(),self.velocity.y())
            if speed>=2:self.begin_flight(self.velocity.x()*1.7,self.velocity.y()*1.7)
            else:self.mode="idle";self.action_until=self.tick+45
            self.update()
    def mouseDoubleClickEvent(self,e):
        if e.button()==Qt.LeftButton:self.toggle_sleep()

if __name__=="__main__":
    app=QApplication(sys.argv);app.setQuitOnLastWindowClosed(False);pet=Puppy();pet.show();sys.exit(app.exec())
