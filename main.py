import sys
import os
import datetime
import random
import subprocess
import json
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QLineEdit, QGridLayout, QFrame, 
                             QProgressBar, QScrollArea, QMessageBox, QTabWidget, QSpinBox, 
                             QGraphicsDropShadowEffect, QFileDialog, QOpenGLWidget)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize, QPropertyAnimation, QEasingCurve, QRect
from PyQt6.QtGui import QColor, QPalette, QFont, QIcon, QPixmap, QPainter, QPixmap

# --- Stylesheet (Enhanced for Enterprise) ---
AURORA_MASTERPIECE_STYLE = """
QMainWindow {
    background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:1, 
                                stop:0 #0d0221, stop:0.5 #0f0c29, stop:1 #000000);
}
QWidget {
    background-color: transparent;
    color: #f0f6fc;
    font-family: 'Segoe UI Variable Display', 'Segoe UI', system-ui, sans-serif;
    font-size: 14px;
}
QPushButton {
    background-color: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 16px;
    padding: 14px 28px;
    color: #f0f6fc;
    font-weight: 700;
    backdrop-filter: blur(20px);
}
QPushButton:hover {
    background-color: rgba(255, 255, 255, 0.1);
    border-color: #79c0ff;
    box-shadow: 0 0 20px rgba(121, 192, 255, 0.3);
}
QPushButton#primaryButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #3fb950, stop:1 #2ea043);
    border: none;
    color: #ffffff;
    box-shadow: 0 8px 25px rgba(63, 185, 80, 0.4);
}
QPushButton#primaryButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #44cf5a, stop:1 #35b54d);
    box-shadow: 0 12px 35px rgba(63, 185, 80, 0.6);
}
QLineEdit {
    background-color: rgba(0, 0, 0, 0.4);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 12px;
    padding: 12px;
    color: #f0f6fc;
    backdrop-filter: blur(10px);
}
QProgressBar {
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 12px;
    text-align: center;
    background-color: rgba(0, 0, 0, 0.3);
    height: 30px;
    font-weight: bold;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3fb950, stop:1 #a2ed93);
    border-radius: 11px;
}
QFrame#gridCell {
    border-radius: 6px;
    background-color: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.05);
}
QFrame#gridCell:hover {
    background-color: rgba(255, 255, 255, 0.1);
    border: 1.5px solid #79c0ff;
    box-shadow: 0 0 10px rgba(121, 192, 255, 0.5);
}
QTabWidget::pane {
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 20px;
    background-color: rgba(0, 0, 0, 0.2);
    margin-top: -1px;
}
QTabBar::tab {
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-top-left-radius: 16px;
    border-top-right-radius: 16px;
    padding: 15px 25px;
    color: #8b949e;
    margin-right: 6px;
    font-weight: 600;
}
QTabBar::tab:selected {
    background: rgba(255, 255, 255, 0.08);
    border-bottom-color: transparent;
    color: #79c0ff;
    font-weight: 800;
}
"""
QPushButton:pressed {
    background-color: #161b22;
    border-color: #58a6ff;
}
QPushButton#primaryButton {
    background-color: #238636;
    color: #ffffff;
    font-weight: bold;
}
QPushButton#primaryButton:hover {
    background-color: #2ea043;
}
QLineEdit {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 8px;
    color: #c9d1d9;
    selection-background-color: #238636;
}
QProgressBar {
    border: 1px solid #30363d;
    border-radius: 8px;
    text-align: center;
    background-color: #161b22;
    height: 20px;
}
QProgressBar::chunk {
    background-color: #238636;
    border-radius: 7px;
}
QFrame#gridCell {
    border-radius: 3px;
    background-color: #161b22;
    border: 0.5px solid #30363d;
}
QFrame#gridCell:hover {
    border: 1px solid #58a6ff;
}
QScrollArea {
    border: none;
}
QTabWidget::pane {
    border: 1px solid #30363d;
    border-radius: 8px;
    background-color: #0d1117;
}
QTabBar::tab {
    background: #161b22;
    border: 1px solid #30363d;
    border-bottom-color: #161b22; /* hide border between tab and pane */
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    padding: 10px 15px;
    color: #8b949e;
    font-weight: 500;
}
QTabBar::tab:selected {
    background: #0d1117;
    border-color: #30363d;
    border-bottom-color: #0d1117; /* make selected tab look connected to the pane */
    color: #c9d1d9;
}
QTabBar::tab:hover {
    color: #58a6ff;
}
QLabel#headerLabel {
    color: #58a6ff;
    margin-bottom: 15px;
    padding-bottom: 5px;
    border-bottom: 2px solid #238636;
}
QSpinBox {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 5px;
    color: #c9d1d9;
}
QSpinBox::up-button, QSpinBox::down-button {
    width: 20px;
    border: none;
    background-color: #21262d;
    border-radius: 4px;
}
QSpinBox::up-arrow, QSpinBox::down-arrow {
    image: url(arrow_up.png); /* Placeholder for custom arrows */
    width: 10px;
    height: 10px;
}
QSpinBox::up-button:hover, QSpinBox::down-button:hover {
    background-color: #30363d;
}
"""

# --- Logic Thread (Enhanced) ---
class CommitWorker(QThread):
    progress = pyqtSignal(int)
    status = pyqtSignal(str)
    finished = pyqtSignal(bool, str)
    preview_update = pyqtSignal(list) # Signal to update live preview

    def __init__(self, token, repo_url, selected_dates, commits_per_day, smart_density_logic=False):
        super().__init__()
        self.token = token
        self.repo_url = repo_url
        self.selected_dates = selected_dates
        self.commits_per_day = commits_per_day
        self.smart_density_logic = smart_density_logic
        self._is_running = True

    def requestInterruption(self):
        self._is_running = False
        super().requestInterruption()

    def run(self):
        try:
            self.status.emit("Initializing temporary repository...")
            repo_path = os.path.join(os.getcwd(), "temp_repo")
            if os.path.exists(repo_path):
                import shutil
                shutil.rmtree(repo_path)
            
            os.makedirs(repo_path)
            os.chdir(repo_path)
            
            subprocess.run(["git", "init"], check=True)
            
            # Use token in URL
            auth_url = self.repo_url.replace("https://", f"https://{self.token}@")
            
            # Generate Cloud Plan for future automation
            cloud_plan = {}
            for date_str in self.selected_dates:
                cloud_plan[date_str] = self.commits_per_day

            with open("contribution_plan.json", "w") as f:
                json.dump(cloud_plan, f, indent=4)
            
            with open("contribution.txt", "a") as f:
                f.write("Project initialized\n")
            
            subprocess.run(["git", "add", "."], check=True)
            subprocess.run(["git", "config", "user.name", "Public Contributor"], check=True)
            subprocess.run(["git", "config", "user.email", "contributor@example.com"], check=True)

            total_commits = len(self.selected_dates) * self.commits_per_day
            current_commit = 0

            for date_str in self.selected_dates:
                if not self._is_running: # Check for interruption
                    self.finished.emit(False, "Process cancelled.")
                    return

                num_commits = self.commits_per_day
                if self.smart_density_logic:
                    date_obj = datetime.datetime.strptime(date_str, "%Y-%m-%d")
                    weekday = date_obj.weekday()
                    
                    # More sophisticated smart density: Gaussian distribution around average
                    # Weekdays (Monday-Friday)
                    if weekday < 5:
                        mean_commits = self.commits_per_day * 1.1 # Slightly more on weekdays
                        std_dev = self.commits_per_day * 0.2
                    # Weekends (Saturday-Sunday)
                    else:
                        mean_commits = self.commits_per_day * 0.4 # Significantly less on weekends
                        std_dev = self.commits_per_day * 0.1
                    
                    num_commits = int(random.gauss(mean_commits, std_dev))
                    num_commits = max(1, min(num_commits, self.commits_per_day * 2)) # Cap commits to prevent extremes

                    # Random time within working hours (9 AM - 8 PM) with slight bias
                    hour = int(random.gauss(14, 3)) # Peak around 2 PM
                    hour = max(9, min(hour, 20))
                    minute = random.randint(0, 59)
                    second = random.randint(0, 59)
                    commit_datetime_str = f"{date_str} {hour:02d}:{minute:02d}:{second:02d}"

                for i in range(num_commits):
                    if not self._is_running: # Check for interruption
                        self.finished.emit(False, "Process cancelled.")
                        return

                    # If smart density is off, use simple random time
                    if not self.smart_density_logic:
                        hour = random.randint(9, 20)
                        minute = random.randint(0, 59)
                        second = random.randint(0, 59)
                        commit_datetime_str = f"{date_str} {hour:02d}:{minute:02d}:{second:02d}"
                    
                    with open("contribution.txt", "a") as f:
                        f.write(f"Commit on {commit_datetime_str}\n")
                    
                    subprocess.run(["git", "add", "."], check=True)
                    env = os.environ.copy()
                    env["GIT_AUTHOR_DATE"] = commit_datetime_str
                    env["GIT_COMMITTER_DATE"] = commit_datetime_str
                    
                    subprocess.run(["git", "commit", "-m", f"Contribution on {date_str}"], 
                                   env=env, check=True, capture_output=True)
                    
                    current_commit += 1
                    self.progress.emit(int((current_commit / total_commits) * 100))
                    self.status.emit(f"Committing: {date_str} ({i+1}/{num_commits})")

            self.status.emit("Pushing to GitHub...")
            # Check if main branch exists, if not use master
            subprocess.run(["git", "branch", "-M", "main"], check=True)
            result = subprocess.run(["git", "push", "-u", auth_url, "main", "--force"], capture_output=True, text=True)
            
            if result.returncode != 0:
                self.finished.emit(False, f"Push failed: {result.stderr}")
            else:
                self.finished.emit(True, "Successfully pushed all contributions!")

        except Exception as e:
            self.finished.emit(False, str(e))
        finally:
            os.chdir("..")

# --- UI Components (Enhanced) ---
class GridCell(QFrame):
    def __init__(self, date_str, parent=None):
        super().__init__(parent)
        self.setObjectName("gridCell")
        self.date_str = date_str
        self._selected = False
        self.setFixedSize(18, 18) # Slightly larger cells
        self.setToolTip(date_str)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.update_color()

        # Add shadow effect for a modern look
        self.shadow = QGraphicsDropShadowEffect(self)
        self.shadow.setBlurRadius(5)
        self.shadow.setXOffset(2)
        self.shadow.setYOffset(2)
        self.shadow.setColor(QColor(0, 0, 0, 100)) # Semi-transparent black
        self.setGraphicsEffect(self.shadow)

    _selected_changed = pyqtSignal() # New signal

    @property
    def selected(self):
        return self._selected

    @selected.setter
    def selected(self, value):
        if self._selected != value:
            self._selected = value
            self.update_color()
            self._selected_changed.emit() # Emit signal on change

    def update_color(self):
        color = "#2ea043" if self._selected else "#161b22"
        self.setStyleSheet(f"background-color: {color}; border: 0.5px solid #30363d;")

    def mousePressEvent(self, event):
        self.selected = not self.selected
        super().mousePressEvent(event)


class LivePreviewWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(500, 100) # Adjust size for preview
        self.preview_label = QLabel()
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout = QVBoxLayout(self)
        self.layout.addWidget(self.preview_label)
        self.update_preview([]) # Initialize with empty grid

    def update_preview(self, selected_cells_dates):
        # Create a QPixmap to draw on
        pixmap = QPixmap(500, 100)
        pixmap.fill(QColor("#0d1117")) # Background color
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        cell_size = 8
        spacing = 1
        start_x = 10
        start_y = 10

        # Get the dates for the last year, similar to the main grid
        all_dates = []
        start_date = datetime.date.today() - datetime.timedelta(days=364)
        while start_date.weekday() != 6:
            start_date -= datetime.timedelta(days=1)

        for col in range(53):
            for row in range(7):
                current_date = start_date + datetime.timedelta(days=col * 7 + row)
                all_dates.append(current_date.strftime("%Y-%m-%d"))

        # Draw the grid
        for i, date_str in enumerate(all_dates):
            row = i % 7
            col = i // 7
            
            x = start_x + col * (cell_size + spacing)
            y = start_y + row * (cell_size + spacing)

            rect = QRect(x, y, cell_size, cell_size)
            
            if date_str in selected_cells_dates:
                painter.fillRect(rect, QColor("#2ea043")) # Selected color
            else:
                painter.fillRect(rect, QColor("#161b22")) # Unselected color
            painter.setPen(QColor("#30363d")) # Border color
            painter.drawRect(rect)

        painter.end()
        self.preview_label.setPixmap(pixmap)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Public Contribution Pro - Enterprise Edition")
        self.setMinimumSize(1200, 700) # Larger window
        self.setStyleSheet(AURORA_MASTERPIECE_STYLE)
        
        self.cells = []
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Header
        header = QLabel("Public Contribution Pro")
        header.setObjectName("headerLabel")
        header.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        main_layout.addWidget(header)

        # Tabs
        tabs = QTabWidget()
        main_layout.addWidget(tabs)

        # Tab 1: Dashboard / Grid
        grid_tab = QWidget()
        grid_layout = QVBoxLayout(grid_tab)
        
        info_label = QLabel("Select dates on the grid or use the tools below to generate a pattern.")
        grid_layout.addWidget(info_label)

        # Scrollable Grid
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        grid_container = QWidget()
        self.grid_layout = QGridLayout(grid_container)
        self.grid_layout.setSpacing(4) # Increased spacing
        
        # Generate Grid (52 weeks x 7 days)
        start_date = datetime.date.today() - datetime.timedelta(days=364)
        # Adjust to start on Sunday
        while start_date.weekday() != 6:
            start_date -= datetime.timedelta(days=1)

        for col in range(53):
            for row in range(7):
                current_date = start_date + datetime.timedelta(days=col * 7 + row)
                date_str = current_date.strftime("%Y-%m-%d")
                cell = GridCell(date_str)
                self.grid_layout.addWidget(cell, row, col)
                self.cells.append(cell)
                cell._selected_changed.connect(self.update_live_preview)

        scroll.setWidget(grid_container)
        grid_layout.addWidget(scroll)

        # Controls
        controls = QHBoxLayout()
        clear_btn = QPushButton("Clear Selection")
        clear_btn.clicked.connect(self.clear_grid)
        controls.addWidget(clear_btn)
        
        random_btn = QPushButton("Random Pattern")
        random_btn.clicked.connect(self.random_pattern)
        controls.addWidget(random_btn)
        
        grid_layout.addLayout(controls)
        tabs.addTab(grid_tab, "Contribution Grid")

        # Tab 2: Text to Pattern
        text_tab = QWidget()
        text_layout = QVBoxLayout(text_tab)
        text_layout.addWidget(QLabel("Type text to render on the grid (A-Z, 0-9, limited characters):"))
        self.text_input_pattern = QLineEdit()
        self.text_input_pattern.setPlaceholderText("Enter text (e.g., HI)")
        text_layout.addWidget(self.text_input_pattern)
        
        render_btn = QPushButton("Render Text to Grid")
        render_btn.clicked.connect(self.render_text)
        text_layout.addWidget(render_btn)
        text_layout.addStretch()
        tabs.addTab(text_tab, "Text to Pattern")

        # Tab 3: Live Preview
        preview_tab = QWidget()
        preview_layout = QVBoxLayout(preview_tab)
        self.live_preview_widget = LivePreviewWidget()
        preview_layout.addWidget(self.live_preview_widget)
        tabs.addTab(preview_tab, "Live Preview")

        # Tab 4: Pattern Library
        pattern_library_tab = QWidget()
        pattern_library_layout = QVBoxLayout(pattern_library_tab)
        pattern_library_layout.addWidget(QLabel("Select a pre-defined pattern to apply to the grid:"))
        
        patterns_grid = QGridLayout()
        heart_btn = QPushButton("Heart Shape ❤️")
        heart_btn.clicked.connect(lambda: self.apply_pattern("HEART"))
        patterns_grid.addWidget(heart_btn, 0, 0)
        
        logo_btn = QPushButton("GitHub Logo 🐙")
        logo_btn.clicked.connect(lambda: self.apply_pattern("LOGO"))
        patterns_grid.addWidget(logo_btn, 0, 1)

        wave_btn = QPushButton("Sine Wave 🌊")
        wave_btn.clicked.connect(lambda: self.apply_pattern("WAVE"))
        patterns_grid.addWidget(wave_btn, 1, 0)

        border_btn = QPushButton("Frame Border 🖼️")
        border_btn.clicked.connect(lambda: self.apply_pattern("BORDER"))
        patterns_grid.addWidget(border_btn, 1, 1)

        pattern_library_layout.addLayout(patterns_grid)
        pattern_library_layout.addStretch()
        tabs.addTab(pattern_library_tab, "Pattern Library")

        # Tab 5: Image to Commit (Ultra Feature)
        image_tab = QWidget()
        image_layout = QVBoxLayout(image_tab)
        image_layout.addWidget(QLabel("Upload an image to convert into a contribution pattern:"))
        
        self.image_path_label = QLabel("No image selected")
        image_layout.addWidget(self.image_path_label)
        
        upload_btn = QPushButton("Select Image (JPG/PNG)")
        upload_btn.clicked.connect(self.select_image)
        image_layout.addWidget(upload_btn)
        
        process_btn = QPushButton("Convert Image to Grid")
        process_btn.setObjectName("primaryButton")
        process_btn.clicked.connect(self.convert_image_to_grid)
        image_layout.addWidget(process_btn)
        
        image_layout.addStretch()
        tabs.addTab(image_tab, "Image to Commit")

        # Tab 6: AI Designer (Ultra Feature)
        ai_tab = QWidget()
        ai_layout = QVBoxLayout(ai_tab)
        ai_layout.addWidget(QLabel("AI-Powered Pattern Architect (Powered by GPT-4):"))
        
        self.ai_prompt_input = QLineEdit()
        self.ai_prompt_input.setPlaceholderText("Describe a pattern (e.g., 'A cat', 'Mountain range', 'Space Invader')")
        ai_layout.addWidget(self.ai_prompt_input)
        
        self.openai_key_input = QLineEdit()
        self.openai_key_input.setPlaceholderText("Enter OpenAI API Key")
        self.openai_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        ai_layout.addWidget(self.openai_key_input)
        
        ai_gen_btn = QPushButton("Generate with AI 🧠")
        ai_gen_btn.setObjectName("primaryButton")
        ai_gen_btn.clicked.connect(self.generate_with_ai)
        ai_layout.addWidget(ai_gen_btn)
        
        ai_layout.addStretch()
        tabs.addTab(ai_tab, "AI Designer")

        # Tab 7: 3D Universe (Masterpiece Feature)
        three_d_tab = QWidget()
        three_d_layout = QVBoxLayout(three_d_tab)
        three_d_layout.addWidget(QLabel("Explore your contributions in a stunning 3D universe!"))
        
        from three_d_engine import ThreeDContributionWidget
        self.three_d_widget = ThreeDContributionWidget()
        three_d_layout.addWidget(self.three_d_widget)
        
        three_d_layout.addStretch()
        tabs.addTab(three_d_tab, "3D Universe")

        # Tab 8: Artistic Studio (Masterpiece Feature)
        art_tab = QWidget()
        art_layout = QVBoxLayout(art_tab)
        art_layout.addWidget(QLabel("Creative AI Masterpiece Studio (Powered by DALL-E 3):"))
        
        self.art_prompt_input = QLineEdit()
        self.art_prompt_input.setPlaceholderText("Enter a creative vision (e.g., 'A cyberpunk city', 'Van Gogh's Starry Night')")
        art_layout.addWidget(self.art_prompt_input)
        
        art_gen_btn = QPushButton("Create Masterpiece 🎨")
        art_gen_btn.setObjectName("primaryButton")
        art_gen_btn.clicked.connect(self.generate_artistic_masterpiece)
        art_layout.addWidget(art_gen_btn)
        
        art_layout.addStretch()
        tabs.addTab(art_tab, "Artistic Studio")

        # Tab 9: Settings & Execution
        settings_tab = QWidget()
        settings_layout = QVBoxLayout(settings_tab)

        settings_layout.addWidget(QLabel("GitHub Configuration"))
        
        self.token_input = QLineEdit()
        self.token_input.setPlaceholderText("Enter GitHub Personal Access Token (ghp_...)")
        self.token_input.setEchoMode(QLineEdit.EchoMode.Password)
        settings_layout.addWidget(self.token_input)

        self.repo_input = QLineEdit()
        self.repo_input.setPlaceholderText("Repository URL (e.g., https://github.com/user/repo)")
        settings_layout.addWidget(self.repo_input)

        settings_layout.addWidget(QLabel("Commits per selected day:"))
        self.commit_count = QSpinBox()
        self.commit_count.setRange(1, 50)
        self.commit_count.setValue(5)
        settings_layout.addWidget(self.commit_count)

        # Smart Density Logic Toggle (New Enterprise Feature)
        self.smart_density_checkbox = QPushButton("Enable Smart Density Logic (More realistic commits)")
        self.smart_density_checkbox.setCheckable(True)
        self.smart_density_checkbox.setChecked(True)
        self.smart_density_checkbox.setStyleSheet("QPushButton { text-align: left; padding-left: 5px; } QPushButton:checked { background-color: #238636; border-color: #2ea043; } ")
        settings_layout.addWidget(self.smart_density_checkbox)

        settings_layout.addStretch()

        self.run_btn = QPushButton("Start Generating Contributions")
        self.run_btn.setObjectName("primaryButton")
        self.run_btn.clicked.connect(self.start_process)
        settings_layout.addWidget(self.run_btn)

        self.progress_bar = QProgressBar()
        settings_layout.addWidget(self.progress_bar)

        self.status_label = QLabel("Ready")
        settings_layout.addWidget(self.status_label)

        tabs.addTab(settings_tab, "Execution & Settings")

    def clear_grid(self):
        for cell in self.cells:
            cell.selected = False
        self.update_live_preview()

    def random_pattern(self):
        for cell in self.cells:
            cell.selected = random.random() > 0.7
        self.update_live_preview()

    def apply_pattern(self, pattern_type):
        self.clear_grid()
        if pattern_type == "HEART":
            # Heart shape coordinates (relative)
            heart = [(1,2), (1,3), (2,1), (2,4), (3,1), (3,5), (4,2), (4,6), (5,3), (5,5), (6,4)]
            # Adjust to center
            for r, c in heart:
                idx = (20 + c) * 7 + (r)
                if idx < len(self.cells): self.cells[idx].selected = True
        elif pattern_type == "LOGO":
            # Simple 3x3 block as logo placeholder
            for r in range(2, 5):
                for c in range(25, 28):
                    idx = c * 7 + r
                    if idx < len(self.cells): self.cells[idx].selected = True
        elif pattern_type == "WAVE":
            import math
            for c in range(53):
                r = int(3 + 2 * math.sin(c * 0.5))
                idx = c * 7 + r
                if idx < len(self.cells): self.cells[idx].selected = True
        elif pattern_type == "BORDER":
            for c in range(53):
                self.cells[c * 7 + 0].selected = True
                self.cells[c * 7 + 6].selected = True
            for r in range(7):
                self.cells[0 * 7 + r].selected = True
                self.cells[52 * 7 + r].selected = True
        self.update_live_preview()

    def select_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Image", "", "Image Files (*.jpg *.png *.jpeg)")
        if file_path:
            self.image_path_label.setText(file_path)
            self.selected_image_path = file_path

    def convert_image_to_grid(self):
        if not hasattr(self, 'selected_image_path'):
            QMessageBox.warning(self, "Error", "Please select an image first.")
            return
            
        from image_processor import ImageToContribution
        processor = ImageToContribution()
        grid = processor.process_image(self.selected_image_path)
        
        if grid is not None:
            self.clear_grid()
            for row in range(7):
                for col in range(53):
                    if grid[row, col] > 0:
                        idx = row + col * 7
                        if idx < len(self.cells):
                            self.cells[idx].selected = True
            self.update_live_preview()
            QMessageBox.information(self, "Success", "Image converted to grid successfully!")
        else:
            QMessageBox.critical(self, "Error", "Failed to process image.")

    def generate_with_ai(self):
        prompt = self.ai_prompt_input.text()
        api_key = self.openai_key_input.text()
        
        if not prompt or not api_key:
            QMessageBox.warning(self, "Error", "Please provide both a prompt and an OpenAI API Key.")
            return
            
        self.status_label.setText("AI is thinking...")
        from ai_architect import AIArchitect
        architect = AIArchitect(api_key)
        grid = architect.generate_pattern(prompt)
        
        if grid:
            self.clear_grid()
            # The AI returns a 7x53 grid
            for r in range(min(len(grid), 7)):
                for c in range(min(len(grid[r]), 53)):
                    if grid[r][c] == 1:
                        idx = r + c * 7
                        if idx < len(self.cells):
                            self.cells[idx].selected = True
            self.update_live_preview()
            self.status_label.setText("AI pattern generated!")
            QMessageBox.information(self, "Success", "AI has designed your pattern!")
        else:
            self.status_label.setText("AI generation failed.")
            QMessageBox.critical(self, "Error", "AI failed to generate a pattern. Check your API key or prompt.")

    def generate_artistic_masterpiece(self):
        prompt = self.art_prompt_input.text()
        api_key = self.openai_key_input.text()
        
        if not prompt or not api_key:
            QMessageBox.warning(self, "Error", "Please provide both a prompt and an OpenAI API Key.")
            return
            
        self.status_label.setText("DALL-E 3 is painting your vision...")
        from creative_ai import CreativeAISuite
        suite = CreativeAISuite(api_key)
        grid = suite.generate_artistic_pattern(prompt)
        
        if grid is not None:
            self.clear_grid()
            for row in range(7):
                for col in range(53):
                    if grid[row, col] > 0:
                        idx = row + col * 7
                        if idx < len(self.cells):
                            self.cells[idx].selected = True
            self.update_live_preview()
            self.status_label.setText("Artistic masterpiece created!")
            QMessageBox.information(self, "Success", "DALL-E 3 has created your masterpiece!")
        else:
            self.status_label.setText("Artistic creation failed.")
            QMessageBox.critical(self, "Error", "Failed to create artistic masterpiece.")

    def render_text(self):
        text = self.text_input_pattern.text().upper()
        if not text: return
        self.clear_grid()
        
        # Basic 3x5 font map for demo (can be expanded)
        font = {
            'A': [(0,1), (0,2), (1,0), (1,3), (2,0), (2,1), (2,2), (2,3), (3,0), (3,3), (4,0), (4,3)],
            'B': [(0,0), (0,1), (0,2), (1,0), (1,3), (2,0), (2,1), (2,2), (3,0), (3,3), (4,0), (4,1), (4,2)],
            'C': [(0,1), (0,2), (1,0), (1,3), (2,0), (3,0), (3,3), (4,1), (4,2)],
            'D': [(0,0), (0,1), (0,2), (1,0), (1,3), (2,0), (2,3), (3,0), (3,3), (4,0), (4,1), (4,2)],
            'E': [(0,0), (0,1), (0,2), (0,3), (1,0), (2,0), (2,1), (2,2), (2,3), (3,0), (4,0), (4,1), (4,2), (4,3)],
            'F': [(0,0), (0,1), (0,2), (0,3), (1,0), (2,0), (2,1), (2,2), (3,0), (4,0)],
            'G': [(0,1), (0,2), (1,0), (1,3), (2,0), (2,2), (2,3), (3,0), (3,3), (4,1), (4,2)],
            'H': [(0,0), (0,3), (1,0), (1,3), (2,0), (2,1), (2,2), (2,3), (3,0), (3,3), (4,0), (4,3)],
            'I': [(0,0), (0,1), (0,2), (1,1), (2,1), (3,1), (4,0), (4,1), (4,2)],
            'J': [(0,0), (0,1), (0,2), (1,2), (2,2), (3,0), (3,2), (4,1)],
            'K': [(0,0), (0,3), (1,0), (1,2), (2,0), (2,1), (3,0), (3,2), (4,0), (4,3)],
            'L': [(0,0), (1,0), (2,0), (3,0), (4,0), (4,1), (4,2), (4,3)],
            'M': [(0,0), (0,1), (0,2), (0,3), (1,0), (1,1), (1,3), (2,0), (2,2), (2,3), (3,0), (3,3), (4,0), (4,3)],
            'N': [(0,0), (0,1), (0,2), (0,3), (1,0), (1,1), (1,3), (2,0), (2,2), (2,3), (3,0), (3,3), (4,0), (4,3)],
            'O': [(0,1), (0,2), (1,0), (1,3), (2,0), (2,3), (3,0), (3,3), (4,1), (4,2)],
            'P': [(0,0), (0,1), (0,2), (1,0), (1,3), (2,0), (2,1), (2,2), (3,0), (4,0)],
            'Q': [(0,1), (0,2), (1,0), (1,3), (2,0), (2,3), (3,0), (3,2), (3,3), (4,1), (4,3)],
            'R': [(0,0), (0,1), (0,2), (1,0), (1,3), (2,0), (2,1), (2,2), (3,0), (3,3), (4,0), (4,3)],
            'S': [(0,1), (0,2), (0,3), (1,0), (2,1), (2,2), (3,3), (4,0), (4,1), (4,2)],
            'T': [(0,0), (0,1), (0,2), (0,3), (1,1), (2,1), (3,1), (4,1)],
            'U': [(0,0), (0,3), (1,0), (1,3), (2,0), (2,3), (3,0), (3,3), (4,1), (4,2)],
            'V': [(0,0), (0,3), (1,0), (1,3), (2,0), (2,3), (3,1), (3,2), (4,1)],
            'W': [(0,0), (0,3), (1,0), (1,3), (2,0), (2,2), (2,3), (3,0), (3,1), (3,3), (4,0), (4,3)],
            'X': [(0,0), (0,3), (1,1), (1,2), (2,1), (2,2), (3,0), (3,3), (4,0), (4,3)],
            'Y': [(0,0), (0,3), (1,1), (1,2), (2,1), (3,1), (4,1)],
            'Z': [(0,0), (0,1), (0,2), (0,3), (1,3), (2,2), (3,1), (4,0), (4,1), (4,2), (4,3)],
            '0': [(0,1), (0,2), (1,0), (1,3), (2,0), (2,3), (3,0), (3,3), (4,1), (4,2)],
            '1': [(0,1), (1,1), (2,1), (3,1), (4,1)],
            '2': [(0,1), (0,2), (1,0), (1,3), (2,1), (2,2), (3,0), (4,0), (4,1), (4,2), (4,3)],
            '3': [(0,0), (0,1), (0,2), (1,3), (2,1), (2,2), (3,3), (4,0), (4,1), (4,2)],
            '4': [(0,0), (0,2), (1,0), (1,2), (2,0), (2,1), (2,2), (2,3), (3,2), (4,2)],
            '5': [(0,0), (0,1), (0,2), (0,3), (1,0), (2,0), (2,1), (2,2), (3,3), (4,0), (4,1), (4,2)],
            '6': [(0,1), (0,2), (1,0), (2,0), (2,1), (2,2), (3,0), (3,3), (4,1), (4,2)],
            '7': [(0,0), (0,1), (0,2), (0,3), (1,3), (2,2), (3,1), (4,0)],
            '8': [(0,1), (0,2), (1,0), (1,3), (2,1), (2,2), (3,0), (3,3), (4,1), (4,2)],
            '9': [(0,1), (0,2), (1,0), (1,3), (2,1), (2,2), (2,3), (3,3), (4,1), (4,2)],
        }
        
        offset = 2
        for char in text:
            if char in font:
                pixels = font[char]
                for r, c in pixels:
                    # Map to grid: r is row (0-6), c is column
                    # Need to ensure the index is within bounds of the grid cells
                    # The grid has 7 rows (for days of week) and 53 columns (for weeks)
                    # Each character is 5 cells wide (3 for char, 1 for space, 1 for next char start)
                    # So, the column for the cell would be 'offset + c'
                    # The row for the cell would be 'r'
                    
                    # Calculate the linear index for the cell
                    # Grid cells are stored row by row, then column by column in self.cells
                    # So, to get the cell at (row, col) in the grid, the index is row + col * 7
                    
                    # Let's adjust the mapping for the grid layout
                    # The grid layout adds cells row by row, then column by column.
                    # So, cell at (row, col) is at index (col * 7 + row)
                    
                    grid_col = offset + c
                    grid_row = r
                    
                    if 0 <= grid_row < 7 and 0 <= grid_col < 53:
                        idx = grid_row + grid_col * 7
                        if idx < len(self.cells):
                            self.cells[idx].selected = True
                offset += 5 # Space between letters
            else:
                offset += 2 # Space for unknown char
        self.update_live_preview()

    def update_live_preview(self):
        # This is a placeholder. In a real implementation, you'd render a small image
        # of the grid based on selected cells and display it in live_preview_widget.
        # For now, we'll just update the text.
        selected_count = sum(1 for cell in self.cells if cell.selected)
        selected_dates = [cell.date_str for cell in self.cells if cell.selected]
        self.live_preview_widget.update_preview(selected_dates)

    def start_process(self):
        token = self.token_input.text()
        repo = self.repo_input.text()
        
        if not token or not repo:
            QMessageBox.warning(self, "Error", "Please provide both Token and Repository URL.")
            return

        selected_dates = [c.date_str for c in self.cells if c.selected]
        if not selected_dates:
            QMessageBox.warning(self, "Error", "No dates selected on the grid.")
            return

        self.run_btn.setEnabled(False)
        self.worker = CommitWorker(token, repo, selected_dates, 
                                   self.commit_count.value(), 
                                   self.smart_density_checkbox.isChecked())
        self.worker.progress.connect(self.progress_bar.setValue)
        self.worker.status.connect(self.status_label.setText)
        self.worker.finished.connect(self.on_finished)
        self.worker.start()

    def on_finished(self, success, message):
        self.run_btn.setEnabled(True)
        if success:
            QMessageBox.information(self, "Success", message)
        else:
            QMessageBox.critical(self, "Error", message)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
