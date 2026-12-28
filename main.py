"""Bài cá nhân 04. Bảng điều khiển mô phỏng 4 thiết bị, hoạt động ngoại tuyến."""
import sys
from PyQt5.QtCore import (QEasingCurve, QDateTime, QEvent, QPropertyAnimation, QSize,
                          Qt, QTimer, QVariantAnimation, QAbstractAnimation)
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import (QApplication, QFrame, QGraphicsOpacityEffect, QHBoxLayout,
                             QLabel, QListWidgetItem, QMainWindow, QPushButton, QWidget)

from ui_smarthome import Ui_MainWindow  # Tự nhập resources_rc.
from graphics import device_picture, progress_picture
from theme import LIGHT, DARK, stylesheet


class SmartHome(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.setWindowIcon(QIcon(":/home/images/logo.svg"))

        # 1. Mỗi dòng gồm tên, ảnh, trạng thái, nút ON và nút OFF từ Designer.
        u = self.ui
        self.devices = {
            "light": (u.title_light, u.pic_light, u.state_light, u.on_light, u.off_light),
            "fan": (u.title_fan, u.pic_fan, u.state_fan, u.on_fan, u.off_fan),
            "ac": (u.title_ac, u.pic_ac, u.state_ac, u.on_ac, u.off_ac),
            "tv": (u.title_tv, u.pic_tv, u.state_tv, u.on_tv, u.off_tv),
        }
        self.cards = {key: self.findChild(QFrame, "card_" + key) for key in self.devices}
        self.click_targets = {}
        self.card_effects = {}
        self.picture_effects = {}
        self.button_effects = {}
        self.animations = {}
        for key, (title, picture, status, _, _) in self.devices.items():
            card = self.cards[key]
            card.setProperty("deviceActive", False)
            for target in (card, title, picture, status):
                target.installEventFilter(self)
                target.setCursor(Qt.PointingHandCursor)
                self.click_targets[target] = key
            self.card_effects[card] = self.add_opacity_effect(card)
            self.picture_effects[picture] = self.add_opacity_effect(picture)
        # Trạng thái dùng chung cho ảnh, nút, nhãn và thống kê. Mở bài luôn tắt.
        self.states = {key: False for key in self.devices}
        self.events = []  # Mới nhất đứng trước. Chỉ giữ trong phiên đang chạy.
        self.angle = 0
        self.ring_value = 0.0
        self.ring_animation = QVariantAnimation(self)
        self.ring_animation.setDuration(520)
        self.ring_animation.setEasingCurve(QEasingCurve.OutCubic)
        self.ring_animation.valueChanged.connect(self.draw_ring)

        # 2. Tương tự btn_on.clicked.connect(...) trong bài một đèn.
        for key, (title, picture, status, on, off) in self.devices.items():
            # k=key giữ đúng tên thiết bị tại thời điểm kết nối từng cặp nút.
            on.clicked.connect(lambda checked, k=key: self.set_device(k, True))
            off.clicked.connect(lambda checked, k=key: self.set_device(k, False))
            on.setAccessibleName("Bật " + title.text().lower())
            off.setAccessibleName("Tắt " + title.text().lower())
            on.setToolTip(on.accessibleName())
            off.setToolTip(off.accessibleName())
        u.all_on.clicked.connect(lambda: self.set_all(True))
        u.all_off.clicked.connect(lambda: self.set_all(False))
        u.btn_light.clicked.connect(lambda: self.set_theme(False))
        u.btn_dark.clicked.connect(lambda: self.set_theme(True))
        u.clear_log.clicked.connect(self.clear_history)
        u.clear_log.setToolTip("Xóa nhật ký, giữ nguyên trạng thái thiết bị")
        for button in self.findChildren(QPushButton):
            button.setCursor(Qt.PointingHandCursor)
            self.button_effects[button] = self.add_opacity_effect(button)
            button.clicked.connect(lambda checked=False, b=button: self.animate_feedback(b))

        # 3. Qt gọi hàm khi đến giờ, không dùng vòng lặp làm treo giao diện.
        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self.update_clock)
        self.clock_timer.setTimerType(Qt.PreciseTimer)
        self.clock_timer.setSingleShot(True)
        self.update_clock()
        self.fan_timer = QTimer(self)
        self.fan_timer.timeout.connect(self.rotate_fan)
        self.set_theme(False)
        self.fit_screen(self.screen().availableGeometry().size())
        self.intro_effect = self.add_opacity_effect(u.centralwidget)
        self.animate_opacity(u.centralwidget, self.intro_effect, 0.0, 420)

    def add_opacity_effect(self, widget):
        effect = QGraphicsOpacityEffect(widget)
        effect.setOpacity(1.0)
        effect.setEnabled(False)
        widget.setGraphicsEffect(effect)
        return effect

    def animate_opacity(self, widget, effect, start, duration):
        # Tránh chồng hiệu ứng của thẻ và ảnh con trên màn hình có tỉ lệ cao.
        for target in list(self.animations):
            if target.isAncestorOf(widget):
                return
            if target is widget or widget.isAncestorOf(target):
                self.animations.pop(target).stop()
                target.graphicsEffect().setEnabled(False)
        effect.setEnabled(True)
        effect.setOpacity(start)
        animation = QPropertyAnimation(effect, b"opacity", self)
        animation.setDuration(duration)
        animation.setStartValue(start)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.OutCubic)
        self.animations[widget] = animation
        def finish():
            if self.animations.get(widget) is animation:
                self.animations.pop(widget)
                effect.setEnabled(False)
        animation.finished.connect(finish)
        animation.start(QAbstractAnimation.DeleteWhenStopped)

    def animate_feedback(self, button):
        self.animate_opacity(button, self.button_effects[button], 0.68, 210)

    def eventFilter(self, watched, event):
        if event.type() == QEvent.MouseButtonRelease and event.button() == Qt.LeftButton:
            key = self.click_targets.get(watched)
            if key is not None:
                self.set_device(key, not self.states[key])
                self.animate_opacity(self.cards[key], self.card_effects[self.cards[key]],
                                     0.72, 260)
                return True
        return super().eventFilter(watched, event)

    def set_device(self, key, value):
        changed = self.states[key] != value
        self.states[key] = value
        # Vẽ lại cả khi nhấn lặp, để nút đang chọn luôn đúng với trạng thái.
        self.render_device(key)
        if changed:
            self.update_summary()
            name = self.devices[key][0].text().lower()
            self.log_event(("Đã bật " if value else "Đã tắt ") + name, value)

    def set_all(self, value):
        changed = [key for key in self.states if self.states[key] != value]
        if not changed:
            return
        for key in changed:
            self.states[key] = value
            self.render_device(key)
        self.update_summary()
        self.log_event("Bật tất cả" if value else "Tắt tất cả", value)

    def render_device(self, key):
        title, picture, status, on, off = self.devices[key]
        value = self.states[key]
        card = self.cards[key]
        on.setChecked(value)
        off.setChecked(not value)
        card.setProperty("deviceActive", value)
        card.style().unpolish(card)
        card.style().polish(card)
        status.setText("●  Đang bật" if value else "●  Đã tắt")
        c = self.colors
        bg, fg = (c["badge"], c["ok"]) if value else (c["soft"], c["sub"])
        status.setStyleSheet(f"background:{bg}; color:{fg}; border-radius:13px;"
                             "font:bold 12px 'Segoe UI';")
        if key == "fan":
            if value and not self.fan_timer.isActive():
                self.fan_timer.start(40)
            elif not value:
                self.fan_timer.stop()
                self.angle = 0
        picture.setPixmap(device_picture(key, value, self.angle if key == "fan" else 0))
        self.animate_opacity(picture, self.picture_effects[picture], 0.4, 300)

    def rotate_fan(self):
        self.angle = (self.angle + 12) % 360
        self.ui.pic_fan.setPixmap(device_picture("fan", True, self.angle))

    def update_summary(self):
        total = len(self.states)
        # Python cộng True như 1, False như 0.
        count = sum(self.states.values())
        self.ui.count.setText(f"{count} / {total}")
        self.ui.remaining.setText(f"{total - count} thiết bị đang tắt")
        if count == self.ring_value:
            self.ring_animation.stop()
            self.ui.ring.setPixmap(progress_picture(count, total))
        else:
            self.ring_animation.stop()
            self.ring_animation.setStartValue(self.ring_value)
            self.ring_animation.setEndValue(float(count))  # Qt cần hai đầu cùng kiểu float.
            self.ring_animation.start()
        self.ui.ring.setAccessibleName(f"{count / total:.0%} thiết bị đang bật")

    def draw_ring(self, value):
        self.ring_value = float(value)
        self.ui.ring.setPixmap(progress_picture(self.ring_value, len(self.states)))

    def update_clock(self):
        now = QDateTime.currentDateTime()
        self.ui.clock.setText(now.toString("HH:mm:ss"))
        self.ui.today.setText(now.toString("dd/MM/yyyy"))
        # Canh thời điểm chuyển giây, kể cả khi lần cập nhật trước bị trễ.
        self.clock_timer.start(1000 - now.time().msec())

    def set_theme(self, dark):
        # Chỉ thay đổi cách hiển thị. Giữ lại self.states và self.events.
        self.colors = DARK if dark else LIGHT
        self.setStyleSheet(stylesheet(self.colors))
        u = self.ui
        u.btn_light.setChecked(not dark)
        u.btn_dark.setChecked(dark)
        mode = "dark" if dark else "light"
        prefix = ":/home/images/"
        u.btn_light.setIcon(QIcon(prefix + ("sun_neutral.svg" if dark else "sun_light.svg")))
        u.btn_dark.setIcon(QIcon(prefix + ("moon_dark.svg" if dark else "moon_neutral.svg")))
        u.all_on.setIcon(QIcon(prefix + "power_white.svg"))
        u.all_off.setIcon(QIcon(prefix + f"power_{mode}.svg"))
        u.historyIcon.setPixmap(QIcon(prefix + f"history_{mode}.svg").pixmap(44, 44))
        u.emptyIcon.setPixmap(QIcon(prefix + "history_neutral.svg").pixmap(84, 84))
        for key in self.devices:
            self.render_device(key)
        self.update_summary()
        self.show_history()

    def log_event(self, message, on):
        time = QDateTime.currentDateTime().toString("HH:mm:ss")
        self.events.insert(0, (time, message, on))
        # Chỉ thêm một hàng, giữ nguyên các hàng trước đó.
        self.insert_row(time, message, on)
        if len(self.events) > 50:
            self.events.pop()
            self.ui.history.takeItem(50)
        self.show_history()

    def clear_history(self):
        self.events.clear()
        self.ui.history.clear()
        self.show_history()

    def show_history(self):
        visible = bool(self.events)
        self.ui.history.setHidden(not visible)
        if self.ui.empty.isHidden() != visible:
            self.ui.empty.setHidden(visible)
        self.ui.clear_log.setEnabled(visible)
        self.ui.history.scrollToTop()

    def insert_row(self, time, message, on):
        history = self.ui.history
        item = QListWidgetItem()
        item.setSizeHint(QSize(0, 44))
        item.setData(Qt.AccessibleTextRole, time + " " + message)
        history.insertItem(0, item)
        row = QWidget()
        line = QHBoxLayout(row)
        line.setContentsMargins(3, 0, 6, 0)
        line.setSpacing(8)
        dot, text, stamp = QLabel("●"), QLabel(message), QLabel(time)
        # Các hàng cũ tự nhận màu từ theme.py khi đổi Sáng/Tối.
        dot.setObjectName("logOn" if on else "logOff")
        text.setObjectName("logMessage")
        stamp.setObjectName("logTime")
        line.addWidget(dot)
        line.addWidget(text, 1)
        line.addWidget(stamp)
        history.setItemWidget(item, row)

    def fit_screen(self, size):
        """Thu gọn bố cục nếu máy chiếu hoặc Windows còn ít chỗ hiển thị."""
        if size.width() >= 1152 and size.height() >= 750:
            return
        u = self.ui
        self.setMinimumSize(920, 530)
        u.header.setFixedHeight(78)
        u.badge.setFixedSize(66, 70)
        u.schoolLogo.setFixedSize(46, 46)
        u.content.setContentsMargins(14, 12, 14, 0)
        u.topRow.setContentsMargins(14, 0, 14, 0)
        u.footer.setContentsMargins(15, 3, 15, 3)
        u.summary.setFixedHeight(126)
        u.ring.setFixedSize(80, 80)
        for _, picture, *_ in self.devices.values():
            picture.setFixedSize(94, 94)
        for box in (u.box_light, u.box_fan, u.box_ac, u.box_tv):
            box.setContentsMargins(14, 7, 14, 12)
        self.resize(min(1120, size.width() - 24), min(724, size.height() - 50))


if __name__ == "__main__":
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(sys.argv)
    window = SmartHome()
    window.show()
    sys.exit(app.exec_())
