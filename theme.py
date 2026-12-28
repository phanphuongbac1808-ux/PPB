"""Bảng màu sáng và tối. Các tên sau dấu # là objectName trong Qt Designer."""

LIGHT = dict(
    bg="#edf2fb", card="#ffffff", line="#e1e9f4", ink="#14213d", sub="#60708a",
    soft="#f2f5fb", active="#edf1ff", accent="#5b52e8", button="#5b52e8",
    hover="#493fd1", badge="#e4faf2", ok="#0b8968", pressed="#e7eaff",
    selected="#ffffff", focus="#a59df8", stripe="#f7f8ff", faint="#8b97ad",
)
DARK = dict(
    bg="#0b1020", card="#141c30", line="#273550", ink="#eef4ff", sub="#aab8d0",
    soft="#1d2940", active="#232c4e", accent="#aaa7ff", button="#685cf6",
    hover="#7b71ff", badge="#143b3c", ok="#6ce8c3", pressed="#23334d",
    selected="#262b4b", focus="#9b91ff", stripe="#1a253b", faint="#71809a",
)


def stylesheet(c):
    css = """
    QWidget#centralwidget {background:@bg;}
    QFrame#header {background:@card; border-bottom:1px solid @line;}
    QLabel, QPushButton {background:transparent; color:@ink; font:14px "Segoe UI";}
    QLabel#heading {font:bold 17px "Segoe UI";}
    QLabel#deviceTitle {font:bold 23px "Segoe UI";}
    QLabel#clock {font:bold 17px "Segoe UI"; color:@ink;}
    QLabel#today {color:@sub; padding-right:9px;}
    QLabel#simulation {font:bold 10px "Segoe UI"; color:@accent;
                       background:@active; border-radius:9px; letter-spacing:0.8px;}
    QFrame#theme {border-radius:13px; background:@soft;}
    QPushButton {border-radius:11px; font:bold 13px "Segoe UI"; background:@soft;
                 color:@sub; border:1px solid transparent; padding:0 12px;}
    QPushButton:hover {background:@pressed; color:@ink; border-color:@line;}
    QPushButton:pressed {border-color:@accent; background:@active;}
    QPushButton:focus {border:2px solid @focus;}
    QPushButton#btn_light, QPushButton#btn_dark {border-radius:10px; font-size:13px;
                                                 padding:0 10px;}
    QPushButton#btn_light:checked, QPushButton#btn_dark:checked {
        background:@selected; color:@accent;}
    QPushButton#all_off {background:@card; border:1px solid @line; color:@accent;
                         padding:0 13px;}
    QPushButton#all_off:hover {background:@active; border-color:@focus;}
    QFrame#card_light, QFrame#card_fan, QFrame#card_ac, QFrame#card_tv, QFrame#logPanel {
        background:@card; border:1px solid @line; border-radius:22px;}
    QFrame#card_light:hover, QFrame#card_fan:hover, QFrame#card_ac:hover, QFrame#card_tv:hover {
        border-color:@focus;}
    QFrame#card_light[deviceActive="true"], QFrame#card_fan[deviceActive="true"],
    QFrame#card_ac[deviceActive="true"], QFrame#card_tv[deviceActive="true"] {
        background:qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                   stop:0 @card, stop:1 @active);
        border:1px solid @focus;}
    QLabel#title_light, QLabel#title_fan, QLabel#title_ac, QLabel#title_tv,
    QLabel#logTitle {font:bold 18px "Segoe UI";}
    QLabel#title_light, QLabel#title_fan, QLabel#title_ac, QLabel#title_tv,
    QLabel#state_light, QLabel#state_fan, QLabel#state_ac, QLabel#state_tv {
        background:transparent;}
    QPushButton#off_light:checked, QPushButton#off_fan:checked,
    QPushButton#off_ac:checked, QPushButton#off_tv:checked {
        background:@pressed; color:@ink; border-color:@faint;}
    QPushButton#all_on, QPushButton#on_light:checked, QPushButton#on_fan:checked,
    QPushButton#on_ac:checked, QPushButton#on_tv:checked {
        background:@button; color:white; border-color:@button;}
    QPushButton#all_on:hover, QPushButton#on_light:hover, QPushButton#on_fan:hover,
    QPushButton#on_ac:hover, QPushButton#on_tv:hover {background:@hover; color:white;}
    QFrame#summary {border:1px solid rgba(255,255,255,28); border-radius:22px;
        background:qlineargradient(x1:0, y1:0, x2:1, y2:0.85,
                                   stop:0 #4338ca, stop:0.55 #6555ed, stop:1 #8873f5);}
    QLabel#summaryTitle {color:white; font:bold 15px "Segoe UI";}
    QLabel#count {color:white; font:bold 39px "Segoe UI";}
    QLabel#remaining {color:#eeeaff; font:13px "Segoe UI";}
    QPushButton#clear_log {font:13px "Segoe UI"; color:@accent; background:@active;
                           padding:0 12px;}
    QPushButton#clear_log:hover {background:@pressed;}
    QPushButton#clear_log:disabled {color:@sub; background:@soft;}
    QLabel#emptyTitle {font:bold 15px "Segoe UI";}
    QLabel#emptyHint {color:@sub; font-size:12px;}
    QListWidget#history {background:transparent; border:0; outline:0;}
    QListWidget#history::item {border-radius:9px;}
    QListWidget#history::item:hover {background:@stripe;}
    QLabel#logOn {color:@ok; font-size:12px;}
    QLabel#logOff {color:@faint; font-size:12px;}
    QLabel#logMessage {color:@ink; font-size:13px;}
    QLabel#logTime {color:@sub; font-size:12px;}
    QScrollBar:vertical {border:0; width:5px; background:transparent;}
    QScrollBar::handle:vertical {background:@pressed; min-height:18px; border-radius:2px;}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {height:0;}
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {background:transparent;}
    QFrame#badge {background:white; border-radius:13px;}
    QLabel#schoolShort {font:bold 12px "Segoe UI"; color:#252a85;}
    QLabel#school {font:bold 17px "Segoe UI"; color:@ink;}
    QLabel#faculty {font:bold 13px "Segoe UI"; color:@sub;}
    QLabel#subject {font:bold 13px "Segoe UI"; color:@accent;}
    QLabel#student {font:bold 17px "Segoe UI";}
    QLabel#studentId {font:14px "Segoe UI"; color:@sub;}
    """
    for name, value in c.items():
        css = css.replace("@" + name, value)
    return css
