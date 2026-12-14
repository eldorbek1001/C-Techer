from PySide6.QtCore import QRect, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QTextCharFormat, QSyntaxHighlighter, QTextFormat
from PySide6.QtWidgets import QPlainTextEdit, QTextEdit, QWidget
from PySide6.QtCore import QRegularExpression


class CppHighlighter(QSyntaxHighlighter):
    def __init__(self, document):
        super().__init__(document)
        self.rules = []
        for words, color in [
            (r"\b(auto|bool|break|case|char|class|const|continue|default|delete|do|double|else|enum|false|float|for|if|int|long|namespace|new|nullptr|private|protected|public|return|short|sizeof|static|std|string|struct|switch|this|true|using|virtual|void|while)\b", "#c792ea"),
            (r"\b(std::cout|std::cin|std::endl|std::string)\b", "#82aaff"),
            (r"\b[0-9]+(\.[0-9]+)?\b", "#f78c6c"),
            (r'"[^"\\]*(\\.[^"\\]*)*"', "#c3e88d"),
            (r"'[^'\\]*(\\.[^'\\]*)*'", "#c3e88d"),
            (r"//[^\n]*", "#697386"),
            (r"#\s*[A-Za-z_]+", "#89ddff"),
        ]:
            fmt = QTextCharFormat()
            fmt.setForeground(QColor(color))
            if words.startswith(r"\b(auto"):
                fmt.setFontWeight(QFont.Weight.DemiBold)
            self.rules.append((QRegularExpression(words), fmt))

    def highlightBlock(self, text):
        for expression, fmt in self.rules:
            matches = expression.globalMatch(text)
            while matches.hasNext():
                match = matches.next()
                self.setFormat(match.capturedStart(), match.capturedLength(), fmt)


class LineNumberArea(QWidget):
    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor

    def sizeHint(self):
        return QSize(self.editor.line_number_width(), 0)

    def paintEvent(self, event):
        self.editor.paint_line_numbers(event)


class CodeEditor(QPlainTextEdit):
    """Plain text C++ editor with syntax colors, line numbers and smart indent."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.line_area = LineNumberArea(self)
        self.blockCountChanged.connect(self.update_line_area_width)
        self.updateRequest.connect(self.update_line_area)
        self.cursorPositionChanged.connect(self.highlight_current_line)
        self.update_line_area_width(0)
        self.highlight_current_line()
        self.highlighter = CppHighlighter(self.document())
        font = QFont("Cascadia Code", 11)
        if not font.exactMatch():
            font = QFont("Consolas", 11)
        self.setFont(font)
        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(" ") * 4)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)

    def line_number_width(self):
        digits = max(3, len(str(max(1, self.blockCount()))))
        return 12 + self.fontMetrics().horizontalAdvance("9") * digits

    def update_line_area_width(self, _):
        self.setViewportMargins(self.line_number_width(), 0, 0, 0)

    def update_line_area(self, rect, dy):
        if dy:
            self.line_area.scroll(0, dy)
        else:
            self.line_area.update(0, rect.y(), self.line_area.width(), rect.height())
        if rect.contains(self.viewport().rect()):
            self.update_line_area_width(0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        rect = self.contentsRect()
        self.line_area.setGeometry(QRect(rect.left(), rect.top(), self.line_number_width(), rect.height()))

    def paint_line_numbers(self, event):
        painter = QPainter(self.line_area)
        painter.fillRect(event.rect(), QColor("#151922"))
        block = self.firstVisibleBlock()
        number = block.blockNumber()
        top = round(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + round(self.blockBoundingRect(block).height())
        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                painter.setPen(QColor("#697386"))
                painter.drawText(0, top, self.line_area.width() - 7, self.fontMetrics().height(),
                                 Qt.AlignmentFlag.AlignRight, str(number + 1))
            block = block.next()
            top = bottom
            bottom = top + round(self.blockBoundingRect(block).height())
            number += 1

    def highlight_current_line(self):
        selections = []
        if not self.isReadOnly():
            selection = QTextEdit.ExtraSelection()
            selection.format.setBackground(QColor("#252b37"))
            selection.format.setProperty(QTextFormat.Property.FullWidthSelection, True)
            selection.cursor = self.textCursor()
            selection.cursor.clearSelection()
            selections.append(selection)
        self.setExtraSelections(selections)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Tab and not event.modifiers():
            self.insertPlainText("    ")
            return
        if event.key() == Qt.Key.Key_Return and not event.modifiers():
            cursor = self.textCursor()
            block = cursor.block().text()
            indent = len(block) - len(block.lstrip(" "))
            stripped = block.strip()
            if stripped.endswith("{"):
                indent += 4
            cursor.insertText("\n" + " " * indent)
            return
        super().keyPressEvent(event)

