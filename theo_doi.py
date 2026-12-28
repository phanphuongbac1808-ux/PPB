"""Chế độ học. Quan sát chính cửa sổ SmartHome và in kết quả ra Terminal."""
import sys
from functools import partial

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication
from main import SmartHome


class TheoDoi:
    def __init__(self, window):
        self.w = window
        self.before = window.states.copy()
        self.log_count = len(window.events)
        self.theme = "Tối" if window.ui.btn_dark.isChecked() else "Sáng"
        self.step = 0
        # main.py đã nối các nút trước. Đến lượt các hàm sau, cửa sổ đã cập nhật.
        for key, (_, _, _, on, off) in window.devices.items():
            self.watch(on, window.set_device, key, True)
            self.watch(off, window.set_device, key, False)
        u = window.ui
        self.watch(u.all_on, window.set_all, True)
        self.watch(u.all_off, window.set_all, False)
        self.watch(u.btn_light, window.set_theme, False)
        self.watch(u.btn_dark, window.set_theme, True)
        self.watch(u.clear_log, window.clear_history)
        print("SMART HOME  |  Chế độ học  |  Bấm nút trong cửa sổ để xem kết quả.")
        print("Khởi động", self.before, flush=True)

    def watch(self, button, handler, *args):
        button.pressed.connect(self.snapshot)
        button.clicked.connect(partial(self.show, button, handler, args))

    def snapshot(self):
        # Có thể người dùng vừa bấm ảnh trên thẻ trước khi nhấn nút này.
        self.before = self.w.states.copy()
        self.log_count = len(self.w.events)

    def show(self, button, handler, args, checked):
        self.step += 1
        w = self.w
        call = handler.__name__ + "(" + ", ".join(repr(v) for v in args) + ")"
        line = handler.__code__.co_firstlineno
        print(f"\n[{self.step:02}] {button.objectName()}.clicked → {call}  (main.py dòng {line})")
        changes = [k for k in w.states if w.states[k] != self.before[k]]
        if changes:
            for key in changes:
                print(f"  self.states['{key}']   {self.before[key]} → {w.states[key]}")
            print("  render_device → update_summary → log_event")
            print("  Nhật ký mới  ·", w.events[0][0], w.events[0][1])
        elif handler == w.set_theme:
            new_theme = "Tối" if w.ui.btn_dark.isChecked() else "Sáng"
            print(f"  Giao diện {self.theme} → {new_theme}. Giữ nguyên thiết bị và nhật ký.")
            self.theme = new_theme
        elif handler == w.clear_history:
            print(f"  Đã xóa {self.log_count} dòng. Trạng thái thiết bị giữ nguyên.")
        else:
            print("  Trạng thái đã đúng yêu cầu. Không ghi thêm nhật ký.")
        print(f"  Đang bật {w.ui.count.text()}  ·  {sum(w.states.values())/len(w.states):.0%}"
              f"  ·  Bộ định thời quạt {'đang chạy' if w.fan_timer.isActive() else 'đã dừng'}",
              flush=True)
        self.before = w.states.copy()
        self.log_count = len(w.events)


if __name__ == "__main__":
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(sys.argv)
    window = SmartHome()
    observer = TheoDoi(window)
    window.show()
    sys.exit(app.exec_())
