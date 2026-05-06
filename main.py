import sys
import random
from PyQt5.QtWidgets import QApplication, QLabel, QWidget, QMenu, QAction, QVBoxLayout, QPushButton, QSlider, QGroupBox, QHBoxLayout, QToolTip, QGraphicsOpacityEffect
from PyQt5.QtGui import QMovie, QCursor, QIcon, QFont
from PyQt5.QtCore import Qt, QTimer, QPoint, QSize, QPropertyAnimation, QEasingCurve, QParallelAnimationGroup

class DesktopPet(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.init_pet()
        
    def init_ui(self):
        # 设置窗口无边框、置顶、背景透明
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.SubWindow)
        self.setAutoFillBackground(False)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.repaint()
        
        # 使用 QLabel 来显示 GIF 动画
        self.label = QLabel(self)
        self.label.setScaledContents(True)

        # 创建用于显示语录的 QLabel
        self.bubble_label = QLabel(self)
        self.bubble_label.setStyleSheet("""
            QLabel {
                background-color: rgba(255, 255, 255, 230);
                border: 2px solid #ffb6c1;
                border-radius: 10px;
                padding: 10px;
                color: #333333;
                font-family: "Microsoft YaHei";
                font-weight: bold;
            }
        """)
        # 调整字体大小
        font = QFont("Microsoft YaHei", 12, QFont.Bold)
        self.bubble_label.setFont(font)
        
        # 增加透明度特效，用于动画
        self.opacity_effect = QGraphicsOpacityEffect()
        self.opacity_effect.setOpacity(0)
        self.bubble_label.setGraphicsEffect(self.opacity_effect)
        self.bubble_label.show() # 保持控件存在，只是透明度为0
        
        self.bubble_timer = QTimer(self)
        self.bubble_timer.timeout.connect(self.hide_quote_animation)
        
    def init_pet(self):
        # 获取基础路径（处理打包后的路径问题）
        if getattr(sys, 'frozen', False):
            base_path = sys._MEIPASS
        else:
            base_path = '.'

        # 动作文件映射
        import os
        self.actions = {
            'daiji': os.path.join(base_path, 'img/daiji.gif'),      # 待机：默认状态
            'fadai': os.path.join(base_path, 'img/fadai.gif'),      # 发呆：随机触发
            'fankun': os.path.join(base_path, 'img/fankun.gif'),    # 犯困：随机触发
            'shuaidao': os.path.join(base_path, 'img/shuaidao.gif'),# 摔倒：拖拽结束时概率触发
            'tiaoyue': os.path.join(base_path, 'img/tiaoyue.gif')   # 跳跃：拖拽时或双击触发
        }
        
        self.current_state = 'daiji'
        self.is_dragging = False
        self.drag_position = QPoint()
        self.target_width = 320  # 默认大小
        
        # 励志语录库 (扩充至100+条)
        self.quotes = [
            "今日不摆烂，明日更灿烂！", "坚持，比天赋更靠谱。", "你若盛开，清风自来。", "别认输，天亮就是出路。",
            "努力，是给自己最好的礼物。", "越努力，越幸运！", "生活再难，也要笑着扛。", "每一步，都算数。",
            "稳住心态，万事皆赢。", "做自己的太阳，无需借光。", "千里之行，始于足下。", "不怕慢，就怕停！",
            "别放弃，最好的还在后面。", "温柔且坚定，万事皆可期。", "心有光，路自明。", "慢慢来，谁都有春天。",
            "向阳而生，逆风翻盘。", "平凡日子，也能闪闪发光。", "脚步不停，未来可期。", "心态稳了，人生就顺了。",
            "把普通活成不普通。", "别怕慢，只怕停。", "先变好，再遇见。", "自律，藏着顶级自由。",
            "心向暖，岁月不寒。", "不抱怨，只争气。", "愿你眼里有光，心中有爱。", "熬过黑暗，自有星辰。",
            "认真生活，就能找到糖。", "别让犹豫，消耗人生。", "前路浩浩荡荡，万事尽可期待。", "以梦为马，不负韶华。",
            "平凡也能活得出彩。", "日子滚烫，人间值得。", "默默努力，惊艳时光。", "善良有尺，温柔有度。",
            "从现在开始，就不算晚。", "心若向阳，何惧彷徨。", "努力的意义，是拥有选择权。", "风雨兼程，只为遇见更好的自己。",
            "保持热爱，奔赴山海。", "别放弃，好运正在路上。", "自律者出众，懒散者出局。", "用努力，撑起所有野心。",
            "生活明朗，万物可爱。", "愿你乘风破浪，光芒万丈。", "每一次坚持，都是蜕变。", "不辜负自己，不将就生活。",
            "心有方向，何惧路长。", "低谷时，更要好好生活。", "温柔上进，百无禁忌。", "愿你全力以赴，满载而归。",
            "把日子过成喜欢的模样。", "前路漫漫，亦有灿灿。", "与其仰望，不如并肩。", "自律给你，最大安全感。",
            "时光不语，静待花开。", "你值得所有美好与温柔。", "稳住节奏，慢慢来就好。", "生活不简单，尽量简单过。",
            "眼里有光，脚下有路。", "越自律，越高级。", "愿你披荆斩棘，仍是少年。", "努力，是人生最亮的光。",
            "不念过往，不畏将来。", "平凡坚守，也能不凡。", "心态对了，路就顺了。", "愿你温柔且有力量。",
            "努力发光，而非被照亮。", "人生没有白走的路。", "向阳而行，不必回头。", "愿你所得，皆你所愿。",
            "不慌不忙，慢慢变强。", "生活再累，也要开心。", "坚持下去，自有惊喜。", "心宽一寸，路宽一丈。",
            "做自己，比什么都重要。", "愿你乘风破浪，所向披靡。", "用微笑，面对所有风浪。", "努力向上，靠近阳光。",
            "每一次跌倒，都是起飞。", "清醒自律，知趣明理。", "认真对待，生活自有回应。", "愿你历经千帆，初心不改。",
            "别让懒惰，耽误自己。", "心怀希望，万事晴朗。", "努力的样子，最耀眼。", "从微小开始，慢慢强大。",
            "即使平凡，也要骄傲。", "不负时光，不负自己。", "愿你温柔坚定，所向皆坦途。", "行动，是最好的解药。",
            "心有热爱，无惧山海。", "你的坚持，终将美好。", "保持清醒，温柔前行。", "日子平凡，也要热烈。",
            "为自己，勇敢一次。", "愿你前程似锦，未来可期。", "不骄不躁，向阳而生。", "生活再苦，也要甜活。",
            "努力，让选择更有底气。", "愿你平安顺遂，万事胜意。", "此生尽兴，赤诚善良。"
        ]

        # 设定定时器用于空闲触发发呆动作
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.idle_action)
        self.timer.start(5000) # 每5秒进行一次状态判定
        
        # 设定定时器用于每10秒触发一次犯困
        self.fankun_timer = QTimer(self)
        self.fankun_timer.timeout.connect(self.fankun_action)
        self.fankun_timer.start(10000) # 每10秒触发
        
        # 加载初始动作
        self.set_action('daiji')
        
        self.show()

    def set_action(self, action_name, loop=True):
        """设置当前动作并播放对应的 GIF"""
        if action_name in self.actions:
            # 如果动作发生改变，重置发呆计时器 (但如果是因为发呆/犯困动作本身，不重置)
            if action_name not in ['fadai', 'fankun'] and hasattr(self, 'timer'):
                self.reset_idle_timer()
                
            self.current_state = action_name
            self.movie = QMovie(self.actions[action_name])
            self.label.setMovie(self.movie)
            self.movie.start()
            # 根据 GIF 尺寸调整窗口大小
            self.movie.frameChanged.connect(self.adjust_size)
            
            # 如果需要完整播放一次后结束
            if not loop:
                # 监听帧改变，当达到最后一帧时停止并恢复待机
                self.movie.frameChanged.connect(self.check_movie_finished)

    def check_movie_finished(self):
        """检查动画是否播放到最后一帧"""
        if hasattr(self, 'movie') and self.movie.currentFrameNumber() == self.movie.frameCount() - 1:
            self.movie.stop()
            self.movie.frameChanged.disconnect(self.check_movie_finished)
            self.set_action('daiji')
            
    def adjust_size(self):
        """确保窗口大小适配缩放后的图片尺寸"""
        size = self.movie.currentImage().size()
        if not size.isEmpty():
            # 设定目标宽度，按比例缩放高度
            target_height = int(size.height() * (self.target_width / size.width()))
            new_size = QSize(self.target_width, target_height)
            
            # 设置 GIF 缩放大小
            self.movie.setScaledSize(new_size)
            
            # 为窗口留出足够的空间来显示上方的气泡（增加100像素高度）
            self.resize(self.target_width, target_height + 100)
            
            # 调整 label 的位置，使其靠下
            self.label.resize(new_size)
            self.label.move(0, 100)
            
            # 调整气泡的位置
            self.bubble_label.move(20, 20)
            
            # 调整一次后断开连接，避免每次帧变化都重置大小
            self.movie.frameChanged.disconnect(self.adjust_size)

    def idle_action(self):
        """空闲5秒时触发发呆动作一次"""
        if self.is_dragging:
            return
            
        # 5秒没有操作，且当前是待机状态时，触发一次发呆
        if self.current_state == 'daiji':
            self.set_action('fadai')
            # 停止发呆定时器，避免连续触发。发呆动作结束后(假设持续3秒)恢复待机
            self.timer.stop()
            QTimer.singleShot(3000, self.recover_from_fadai)

    def recover_from_fadai(self):
        """发呆结束后恢复待机"""
        if not self.is_dragging:
            self.set_action('daiji')

    def fankun_action(self):
        """每10秒触发一次犯困动作"""
        if self.is_dragging:
            return
            
        # 仅在待机状态时触发犯困，避免打断其他动作
        if self.current_state == 'daiji':
            self.set_action('fankun')
            # 犯困动作结束后(假设持续3秒)恢复待机
            QTimer.singleShot(3000, self.recover_from_fankun)

    def recover_from_fankun(self):
        """犯困结束后恢复待机"""
        if not self.is_dragging:
            self.set_action('daiji')

    def reset_idle_timer(self):
        """重置空闲定时器"""
        if hasattr(self, 'timer'):
            self.timer.start(5000)

    def show_quote(self):
        """随机显示一句励志语录，带动画效果"""
        quote = random.choice(self.quotes)
        self.bubble_label.setText(quote)
        self.bubble_label.adjustSize()
        
        # 停止可能正在运行的动画
        if hasattr(self, 'anim_group') and self.anim_group.state() == QParallelAnimationGroup.Running:
            self.anim_group.stop()
        if hasattr(self, 'anim_group_out') and self.anim_group_out.state() == QParallelAnimationGroup.Running:
            self.anim_group_out.stop()
            
        # 居中显示气泡
        x = (self.width() - self.bubble_label.width()) // 2
        start_y = 50
        end_y = 20
        self.bubble_label.move(x, start_y)
        
        # 淡入动画
        self.anim_opacity = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.anim_opacity.setDuration(400)
        self.anim_opacity.setStartValue(self.opacity_effect.opacity())
        self.anim_opacity.setEndValue(1)
        
        # 向上浮动动画
        self.anim_pos = QPropertyAnimation(self.bubble_label, b"pos")
        self.anim_pos.setDuration(400)
        self.anim_pos.setStartValue(QPoint(x, start_y))
        self.anim_pos.setEndValue(QPoint(x, end_y))
        self.anim_pos.setEasingCurve(QEasingCurve.OutBack) # 增加一点回弹效果，更灵动
        
        self.anim_group = QParallelAnimationGroup()
        self.anim_group.addAnimation(self.anim_opacity)
        self.anim_group.addAnimation(self.anim_pos)
        self.anim_group.start()
        
        # 显示3秒后自动隐藏
        self.bubble_timer.start(3000)

    def hide_quote_animation(self):
        """隐藏气泡的动画效果（淡出并微微上浮）"""
        self.bubble_timer.stop()
        
        if hasattr(self, 'anim_group') and self.anim_group.state() == QParallelAnimationGroup.Running:
            self.anim_group.stop()

        x = self.bubble_label.x()
        y = self.bubble_label.y()
        
        # 淡出动画
        self.anim_opacity_out = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.anim_opacity_out.setDuration(300)
        self.anim_opacity_out.setStartValue(self.opacity_effect.opacity())
        self.anim_opacity_out.setEndValue(0)
        
        # 向上消失动画
        self.anim_pos_out = QPropertyAnimation(self.bubble_label, b"pos")
        self.anim_pos_out.setDuration(300)
        self.anim_pos_out.setStartValue(QPoint(x, y))
        self.anim_pos_out.setEndValue(QPoint(x, y - 15))
        
        self.anim_group_out = QParallelAnimationGroup()
        self.anim_group_out.addAnimation(self.anim_opacity_out)
        self.anim_group_out.addAnimation(self.anim_pos_out)
        self.anim_group_out.start()

    def mousePressEvent(self, event):
        """鼠标按下：开始拖拽，记录按下的位置用于判断是否是点击"""
        if event.button() == Qt.LeftButton:
            # 只有点击在宠物身上才有效 (过滤掉点击在空白气泡区域)
            if self.label.geometry().contains(event.pos()):
                self.is_dragging = True
                self.drag_position = event.globalPos() - self.pos()
                # 记录按下时的全局坐标，用于在释放时判断鼠标是否移动过
                self.press_global_pos = event.globalPos()
                event.accept()
                # 注意：这里不再直接切换为跳跃动作，而是等真的移动了才切换
                self.timer.stop() # 拖拽时停止发呆动作

    def mouseMoveEvent(self, event):
        """鼠标移动：跟随鼠标，动作变为跳跃"""
        if Qt.LeftButton and self.is_dragging:
            # 只有当鼠标真正移动了，才切换为跳跃动作
            if self.current_state != 'tiaoyue':
                self.set_action('tiaoyue')
            self.move(event.globalPos() - self.drag_position)
            event.accept()

    def mouseReleaseEvent(self, event):
        """鼠标释放：结束拖拽。如果是点击则摔倒并说话，如果是拖拽结束则恢复待机"""
        if event.button() == Qt.LeftButton and self.is_dragging:
            self.is_dragging = False
            self.reset_idle_timer() # 恢复空闲计时器
            
            # 判断按下和释放时的位置差异，如果很小，则认为是“点击”
            if hasattr(self, 'press_global_pos'):
                diff = event.globalPos() - self.press_global_pos
                # 如果移动距离小于 5 个像素，认为是单纯的点击
                if diff.manhattanLength() < 5:
                    self.set_action('shuaidao')
                    self.show_quote() # 说话
                    # 摔倒后2秒自动恢复待机
                    QTimer.singleShot(2000, lambda: self.set_action('daiji') if not self.is_dragging else None)
                else:
                    # 拖拽结束，如果是跳跃动作，让它完整播放完当前这一遍再恢复待机
                    if self.current_state == 'tiaoyue':
                        self.movie.frameChanged.connect(self.check_movie_finished)
                    else:
                        self.set_action('daiji')
            else:
                self.set_action('daiji')
                
            event.accept()

    def mouseDoubleClickEvent(self, event):
        """鼠标双击：触发跳跃"""
        if event.button() == Qt.LeftButton:
            self.reset_idle_timer() # 重置空闲计时器
            self.set_action('tiaoyue')
            # 跳跃动作展示2秒后恢复待机
            QTimer.singleShot(2000, lambda: self.set_action('daiji') if not self.is_dragging else None)

    def contextMenuEvent(self, event):
        """右键菜单：打开控制面板或退出程序"""
        menu = QMenu(self)
        
        control_action = QAction("打开控制面板", self)
        control_action.triggered.connect(self.show_control_panel)
        menu.addAction(control_action)
        
        menu.addSeparator()
        
        quit_action = QAction("退出桌宠", self)
        quit_action.triggered.connect(self.quit_app)
        menu.addAction(quit_action)
        
        menu.exec_(QCursor.pos())

    def show_control_panel(self):
        """显示控制面板"""
        if not hasattr(self, 'control_panel') or not self.control_panel.isVisible():
            self.control_panel = ControlPanel(self)
            self.control_panel.show()

    def update_size(self, width):
        """更新桌宠大小"""
        self.target_width = width
        # 重新连接以更新大小
        self.movie.frameChanged.connect(self.adjust_size)
        # 立即触发一次更新
        self.adjust_size()

    def quit_app(self):
        """退出程序"""
        QApplication.quit()

class ControlPanel(QWidget):
    def __init__(self, pet):
        super().__init__()
        self.pet = pet
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle('桌宠控制面板')
        self.resize(400, 350)  # 将 setFixedSize 改为 resize，并调大初始尺寸
        
        # 确保控制面板在顶层
        self.setWindowFlags(Qt.WindowStaysOnTopHint)

        # 增加整体字体大小
        font = self.font()
        font.setPointSize(12)
        self.setFont(font)

        layout = QVBoxLayout()
        layout.setSpacing(15)  # 增加组件间距
        layout.setContentsMargins(20, 20, 20, 20)  # 增加边距

        # 动作控制组
        action_group = QGroupBox("动作控制")
        action_group.setFont(font)
        action_layout = QVBoxLayout()
        action_layout.setSpacing(10)
        
        btn_layout1 = QHBoxLayout()
        btn_daiji = QPushButton('待机')
        btn_daiji.setMinimumHeight(40)  # 增加按钮高度
        btn_daiji.clicked.connect(lambda: self.pet.set_action('daiji'))
        btn_fadai = QPushButton('发呆')
        btn_fadai.setMinimumHeight(40)
        btn_fadai.clicked.connect(lambda: self.pet.set_action('fadai'))
        btn_layout1.addWidget(btn_daiji)
        btn_layout1.addWidget(btn_fadai)

        btn_layout2 = QHBoxLayout()
        btn_fankun = QPushButton('犯困')
        btn_fankun.setMinimumHeight(40)
        btn_fankun.clicked.connect(lambda: self.pet.set_action('fankun'))
        btn_tiaoyue = QPushButton('跳跃')
        btn_tiaoyue.setMinimumHeight(40)
        btn_tiaoyue.clicked.connect(lambda: self.pet.set_action('tiaoyue'))
        btn_layout2.addWidget(btn_fankun)
        btn_layout2.addWidget(btn_tiaoyue)
        
        btn_shuaidao = QPushButton('摔倒')
        btn_shuaidao.setMinimumHeight(40)
        btn_shuaidao.clicked.connect(lambda: self.pet.set_action('shuaidao'))

        action_layout.addLayout(btn_layout1)
        action_layout.addLayout(btn_layout2)
        action_layout.addWidget(btn_shuaidao)
        action_group.setLayout(action_layout)

        # 大小控制组
        size_group = QGroupBox("大小控制")
        size_group.setFont(font)
        size_layout = QVBoxLayout()
        size_layout.setSpacing(15)
        
        self.size_label = QLabel(f'当前宽度: {self.pet.target_width}px')
        
        self.size_slider = QSlider(Qt.Horizontal)
        self.size_slider.setMinimumHeight(30) # 增加滑块高度
        self.size_slider.setMinimum(50)
        self.size_slider.setMaximum(500)
        self.size_slider.setValue(self.pet.target_width)
        self.size_slider.setTickPosition(QSlider.TicksBelow)
        self.size_slider.setTickInterval(50)
        self.size_slider.valueChanged.connect(self.on_size_changed)

        size_layout.addWidget(self.size_label)
        size_layout.addWidget(self.size_slider)
        size_group.setLayout(size_layout)

        layout.addWidget(action_group)
        layout.addWidget(size_group)
        
        self.setLayout(layout)

    def on_size_changed(self, value):
        self.size_label.setText(f'当前宽度: {value}px')
        self.pet.update_size(value)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    pet = DesktopPet()
    sys.exit(app.exec_())
