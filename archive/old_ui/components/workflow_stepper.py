"""
Workflow Stepper Component
A horizontal step indicator showing processing stages
"""
from enum import Enum
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame
)
from PyQt6.QtCore import Qt, QTimer, pyqtProperty, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush


class StepStatus(Enum):
    """Status of a workflow step"""
    PENDING = "pending"
    ACTIVE = "active"
    COMPLETE = "complete"
    ERROR = "error"


class StepIndicator(QWidget):
    """A single step indicator circle"""

    def __init__(self, step_number: int, parent=None):
        super().__init__(parent)

        self.step_number = step_number
        self._status = StepStatus.PENDING
        self._pulse_opacity = 0.0

        # Pulse animation for active state
        self._pulse_timer = QTimer(self)
        self._pulse_timer.timeout.connect(self._update_pulse)
        self._pulse_direction = 1

        self.setFixedSize(36, 36)

    @property
    def status(self) -> StepStatus:
        return self._status

    @status.setter
    def status(self, value: StepStatus):
        self._status = value

        if value == StepStatus.ACTIVE:
            self._pulse_timer.start(50)
        else:
            self._pulse_timer.stop()
            self._pulse_opacity = 0.0

        self.update()

    def _update_pulse(self):
        """Update pulse animation"""
        self._pulse_opacity += 0.05 * self._pulse_direction

        if self._pulse_opacity >= 0.5:
            self._pulse_direction = -1
        elif self._pulse_opacity <= 0.0:
            self._pulse_direction = 1

        self.update()

    def paintEvent(self, event):
        """Paint the step indicator"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Colors based on status - Updated to red theme
        colors = {
            StepStatus.PENDING: ('#E9ECEF', '#ADB5BD', '#6C757D'),  # bg, border, text
            StepStatus.ACTIVE: ('#DC2626', '#DC2626', '#FFFFFF'),  # Red theme
            StepStatus.COMPLETE: ('#22C55E', '#22C55E', '#FFFFFF'),
            StepStatus.ERROR: ('#EF4444', '#EF4444', '#FFFFFF'),
        }

        bg_color, border_color, text_color = colors.get(
            self._status,
            colors[StepStatus.PENDING]
        )

        # Draw outer circle
        rect = self.rect().adjusted(2, 2, -2, -2)

        if self._status == StepStatus.PENDING:
            # Outlined circle for pending
            painter.setPen(QPen(QColor(border_color), 2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
        else:
            # Filled circle for other states
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor(bg_color)))

        painter.drawEllipse(rect)

        # Draw pulse effect for active state - Updated to red theme
        if self._status == StepStatus.ACTIVE and self._pulse_opacity > 0:
            pulse_color = QColor('#DC2626')
            pulse_color.setAlphaF(self._pulse_opacity)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(pulse_color))
            pulse_rect = rect.adjusted(-4, -4, 4, 4)
            painter.drawEllipse(pulse_rect)

            # Redraw the main circle on top
            painter.setBrush(QBrush(QColor(bg_color)))
            painter.drawEllipse(rect)

        # Draw text or checkmark
        painter.setPen(QPen(QColor(text_color)))

        if self._status == StepStatus.COMPLETE:
            # Draw checkmark
            font = painter.font()
            font.setPointSize(14)
            font.setBold(True)
            painter.setFont(font)
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, "✓")
        elif self._status == StepStatus.ERROR:
            # Draw X
            font = painter.font()
            font.setPointSize(14)
            font.setBold(True)
            painter.setFont(font)
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, "✕")
        else:
            # Draw number
            font = painter.font()
            font.setPointSize(12)
            font.setBold(True)
            painter.setFont(font)
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(self.step_number))


class StepConnector(QWidget):
    """A line connecting two steps"""

    def __init__(self, parent=None):
        super().__init__(parent)

        self._progress = 0.0  # 0.0 to 1.0

        self.setFixedHeight(4)
        self.setMinimumWidth(40)

    @property
    def progress(self) -> float:
        return self._progress

    @progress.setter
    def progress(self, value: float):
        self._progress = max(0.0, min(1.0, value))
        self.update()

    def paintEvent(self, event):
        """Paint the connector line"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Background line
        bg_color = QColor('#E9ECEF')
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(bg_color))
        painter.drawRoundedRect(self.rect(), 2, 2)

        # Progress line - Updated to red theme
        if self._progress > 0:
            progress_color = QColor('#DC2626')
            painter.setBrush(QBrush(progress_color))
            progress_width = int(self.width() * self._progress)
            progress_rect = self.rect()
            progress_rect.setWidth(progress_width)
            painter.drawRoundedRect(progress_rect, 2, 2)


class WorkflowStep(QWidget):
    """A single workflow step with indicator and label"""

    def __init__(self, step_number: int, label: str, parent=None):
        super().__init__(parent)

        self.step_number = step_number
        self.label = label

        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        # Step indicator
        self.indicator = StepIndicator(self.step_number)
        layout.addWidget(self.indicator, 0, Qt.AlignmentFlag.AlignHCenter)

        # Label
        self.label_widget = QLabel(self.label)
        self.label_widget.setObjectName("mutedText")
        self.label_widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.label_widget)

    @property
    def status(self) -> StepStatus:
        return self.indicator.status

    @status.setter
    def status(self, value: StepStatus):
        self.indicator.status = value

        # Update label color based on status - Updated to red theme
        if value == StepStatus.ACTIVE:
            self.label_widget.setStyleSheet("color: #DC2626; font-weight: 500;")
        elif value == StepStatus.COMPLETE:
            self.label_widget.setStyleSheet("color: #22C55E; font-weight: 500;")
        elif value == StepStatus.ERROR:
            self.label_widget.setStyleSheet("color: #EF4444; font-weight: 500;")
        else:
            self.label_widget.setStyleSheet("color: #6C757D;")


class WorkflowStepper(QWidget):
    """A horizontal stepper showing workflow progress"""

    # Step definitions
    STEPS = [
        ("上传", "upload"),
        ("OCR", "ocr"),
        ("索引", "index"),
        ("匹配", "match"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)

        self._current_step = 0
        self._init_ui()

    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 16, 24, 16)
        layout.setSpacing(0)

        self.steps = []
        self.connectors = []

        for i, (label, _) in enumerate(self.STEPS):
            # Add step
            step = WorkflowStep(i + 1, label)
            self.steps.append(step)
            layout.addWidget(step)

            # Add connector between steps
            if i < len(self.STEPS) - 1:
                connector = StepConnector()
                self.connectors.append(connector)
                layout.addWidget(connector, 1)  # Stretch to fill space

        # Styling
        self.setStyleSheet("""
            WorkflowStepper {
                background-color: white;
                border: 1px solid #DEE2E6;
                border-radius: 12px;
            }
        """)

    def set_current_step(self, step_index: int):
        """Set the current active step (0-based index)"""
        self._current_step = step_index

        for i, step in enumerate(self.steps):
            if i < step_index:
                step.status = StepStatus.COMPLETE
            elif i == step_index:
                step.status = StepStatus.ACTIVE
            else:
                step.status = StepStatus.PENDING

        # Update connectors
        for i, connector in enumerate(self.connectors):
            if i < step_index:
                connector.progress = 1.0
            elif i == step_index:
                connector.progress = 0.5  # Partially filled for current
            else:
                connector.progress = 0.0

    def set_step_error(self, step_index: int):
        """Mark a step as having an error"""
        if 0 <= step_index < len(self.steps):
            self.steps[step_index].status = StepStatus.ERROR

    def set_step_by_stage(self, stage: str):
        """Set current step by stage name"""
        stage_to_step = {
            "extract": 0,  # Part of upload
            "upload": 0,
            "ocr": 1,
            "index": 2,
            "match": 3,
            "complete": 4,  # All complete
        }

        step = stage_to_step.get(stage, 0)
        if step >= len(self.STEPS):
            # All complete
            for s in self.steps:
                s.status = StepStatus.COMPLETE
            for c in self.connectors:
                c.progress = 1.0
        else:
            self.set_current_step(step)

    def reset(self):
        """Reset all steps to pending"""
        for step in self.steps:
            step.status = StepStatus.PENDING
        for connector in self.connectors:
            connector.progress = 0.0
        self._current_step = 0
