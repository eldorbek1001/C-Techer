from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QProgressBar, QPushButton,
                               QScrollArea, QVBoxLayout, QWidget)


def card(parent_layout=None, object_name="card"):
    widget = QFrame()
    widget.setObjectName(object_name)
    widget.setFrameShape(QFrame.Shape.StyledPanel)
    if parent_layout is not None:
        parent_layout.addWidget(widget)
    return widget


def title(text, size=20):
    label = QLabel(text)
    label.setObjectName("pageTitle")
    label.setProperty("pointSize", size)
    label.setWordWrap(True)
    return label


def muted(text):
    label = QLabel(text)
    label.setObjectName("muted")
    label.setWordWrap(True)
    return label


def button(text, callback=None, kind="secondary"):
    result = QPushButton(text)
    result.setProperty("kind", kind)
    if callback:
        result.clicked.connect(callback)
    return result


def scroll_page(content=None):
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    if content is None:
        content = QWidget()
    scroll.setWidget(content)
    return scroll, content


def progress_bar(value=0):
    bar = QProgressBar()
    bar.setRange(0, 100)
    bar.setValue(max(0, min(100, int(value))))
    bar.setTextVisible(True)
    return bar


def section_header(text, subtitle=""):
    block = QWidget()
    layout = QVBoxLayout(block)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(4)
    layout.addWidget(title(text))
    if subtitle:
        layout.addWidget(muted(subtitle))
    return block


def row(*widgets, spacing=10):
    layout = QHBoxLayout()
    layout.setSpacing(spacing)
    for item in widgets:
        if isinstance(item, QWidget):
            layout.addWidget(item)
        else:
            layout.addLayout(item)
    return layout

