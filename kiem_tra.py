"""Kiểm tra tự động bằng sự kiện nhấn chuột của Qt, không cần thiết bị thật."""
from itertools import product
from PyQt5.QtCore import Qt, QSize, QDateTime
from PyQt5.QtTest import QTest, QSignalSpy
from PyQt5.QtWidgets import QApplication
from main import SmartHome
from graphics import progress_picture
from theme import LIGHT, DARK


def click(button):
    QTest.mouseClick(button, Qt.LeftButton)
    QApplication.processEvents()


def check_history(w):
    history = w.ui.history
    assert history.count() == len(w.events)
    for i, (time, message, _) in enumerate(w.events):
        item = history.item(i)
        assert item.data(Qt.AccessibleTextRole) == time + " " + message
        assert history.itemWidget(item) is not None


def test_home():
    app = QApplication.instance() or QApplication([])
    w = SmartHome()
    w.setAttribute(Qt.WA_DontShowOnScreen)
    w.show()
    app.processEvents()
    u = w.ui
    assert u.student.text() == "Phan Phương Bắc" and u.studentId.text() == "MSSV 23161229"
    assert u.schoolShort.text() == "HCMUTE" and not u.schoolLogo.pixmap().isNull()
    assert "ITFA336064" in u.subject.text() and "ĐIỆN" in u.faculty.text()
    assert not any(w.states.values()) and not w.events
    assert u.empty.isVisible() and not u.clear_log.isEnabled()
    assert list(w.devices) == ["light", "fan", "ac", "tv"]
    images_off = {k: d[1].pixmap().toImage() for k, d in w.devices.items()}

    for values in product([False, True], repeat=4):
        for key, on in zip(w.devices, values):
            before = w.states.copy()
            old_log = w.events.copy()
            click(w.devices[key][3 if on else 4])
            assert w.states == {**before, key: on}
            if before[key] == on:
                assert old_log == w.events
            else:
                assert len(w.events) == len(old_log) + 1
                assert w.devices[key][0].text().lower() in w.events[0][1]
        backup = w.events.copy()
        for dark in (True, False):
            click(u.btn_dark if dark else u.btn_light)
            assert w.colors == (DARK if dark else LIGHT)
            assert w.colors["bg"] in w.styleSheet()
            assert (u.btn_dark.isChecked(), u.btn_light.isChecked()) == (dark, not dark)
            assert list(w.states.values()) == list(values)
            assert w.events == backup and u.history.count() == len(backup)
            check_history(w)
            assert u.count.text() == f"{sum(values)} / 4"
            assert u.ring.accessibleName() == f"{sum(values)/4:.0%} thiết bị đang bật"
            assert u.remaining.text().startswith(str(4 - sum(values)))
            assert not u.ring.pixmap().isNull()
            # Kiểm tra ảnh sau hiệu ứng, kể cả khi nhãn văn bản đã đúng.
            if w.ring_animation.state() == w.ring_animation.Running:
                w.ring_animation.setCurrentTime(w.ring_animation.duration())
            count = sum(values)
            assert w.ring_value == count
            assert u.ring.pixmap().toImage() == progress_picture(count, 4).toImage()
            assert w.fan_timer.isActive() == w.states["fan"]
            for k, (_, pic, status, btn_on, btn_off) in w.devices.items():
                value = w.states[k]
                assert not pic.pixmap().isNull()
                assert (pic.pixmap().toImage() != images_off[k]) == value
                assert btn_on.isChecked() == value and btn_off.isChecked() != value
                assert ("Đang bật" if value else "Đã tắt") in status.text()

    click(u.all_off)
    assert not any(w.states.values()) and not w.fan_timer.isActive()
    QTest.qWait(700)
    assert w.ring_value == 0
    assert u.ring.pixmap().toImage() == progress_picture(0, 4).toImage()
    assert not w.animations
    # Ảnh và nút phải còn hiển thị sau khi hiệu ứng mờ kết thúc.
    frame = w.grab().toImage()
    for _, pic, _, _, off in w.devices.values():
        for widget in (pic, off):
            assert not widget.graphicsEffect().isEnabled()
            point = widget.mapTo(w, widget.rect().topLeft())
            scale = frame.devicePixelRatioF()
            area = frame.copy(round(point.x()*scale), round(point.y()*scale),
                              round(widget.width()*scale), round(widget.height()*scale))
            assert len({area.pixel(x,y) for x in range(0,area.width(),3)
                        for y in range(0,area.height(),3)}) > 15
    snapshot = w.events.copy()
    click(u.all_off)
    assert w.events == snapshot
    click(u.all_on)
    assert all(w.states.values()) and u.count.text() == "4 / 4"
    snapshot = w.events.copy()
    click(u.all_on)
    assert snapshot == w.events
    first = u.pic_fan.pixmap().toImage()
    QTest.qWait(115)
    assert first != u.pic_fan.pixmap().toImage()
    click(u.off_fan)
    assert not w.fan_timer.isActive() and w.angle == 0
    click(u.pic_light)
    assert not w.states["light"] and not w.cards["light"].property("deviceActive")
    click(u.title_light)
    assert w.states["light"] and w.cards["light"].property("deviceActive")
    click(u.clear_log)
    assert not w.events and u.empty.isVisible() and u.count.text() == "3 / 4"
    for i in range(52):
        click(u.all_off if i % 2 == 0 else u.all_on)
    assert len(w.events) == u.history.count() == 50
    assert w.events[0][1] == "Bật tất cả"
    check_history(w)
    # Thu nhỏ khi nhật ký đã đầy. Cột thời gian phải nằm trong vùng hiển thị.
    w.fit_screen(QSize(944, 580))
    QTest.qWait(100)
    assert u.history.itemWidget(u.history.item(0)).width() <= u.history.viewport().width()
    click(u.btn_dark)
    check_history(w)
    assert w.states == dict.fromkeys(w.devices, True)
    # Kiểm tra hai lần chuyển giây thật, kể cả lúc vừa đổi giao diện.
    timer = QSignalSpy(w.clock_timer.timeout)
    assert timer.wait(2200)
    initial = u.clock.text()
    assert timer.wait(2200)
    assert initial != u.clock.text()
    now = QDateTime.currentDateTime()
    assert u.clock.text() == now.toString("HH:mm:ss")
    assert u.today.text() == now.toString("dd/MM/yyyy")
    w.close()
    new_window = SmartHome()
    assert not any(new_window.states.values()) and not new_window.events
    new_window.close()
    print("02 OK · 16 tổ hợp × 2 giao diện, quạt, đồng hồ, nhật ký và lệnh chung.")


if __name__ == "__main__":
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    test_home()
