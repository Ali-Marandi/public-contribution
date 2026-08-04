import sys
import os
import datetime
import random
import subprocess
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QLineEdit, QGridLayout, QFrame, 
                             QProgressBar, QScrollArea, QMessageBox, QTabWidget, QSpinBox)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QColor, QPalette, QFont, QIcon

# --- Stylesheet ---
DARK_STYLE = """
QMainWindow {
    background-color: #0d1117;
}
QWidget {
    background-color: #0d1117;
    color: #c9d1d9;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}
QPushButton {
    background-color: #21262d;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 8px 16px;
    color: #c9d1d9;
}
QPushButton:hover {
    background-color: #30363d;
    border-color: #8b949e;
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
    background-color: #0d1117;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 6px;
    color: #c9d1d9;
}
QProgressBar {
    border: 1px solid #30363d;
    border-radius: 6px;
    text-align: center;
    background-color: #161b22;
}
QProgressBar::chunk {
    background-color: #238636;
}
QFrame#gridCell {
    border-radius: 2px;
}
QScrollArea {
    border: none;
}
QTabWidget::pane {
    border: 1px solid #30363d;
    top: -1px;
}
QTabBar::tab {
    background: #161b22;
    border: 1px solid #30363d;
    padding: 8px 12px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
}
QTabBar::tab:selected {
    background: #0d1117;
    border-bottom-color: #0d1117;
}
"""

# --- Logic Thread ---
class CommitWorker(QThread):
    progress = pyqtSignal(int)
    status = pyqtSignal(str)
    finished = pyqtSignal(bool, str)

    def __init__(self, token, repo_url, selected_dates, commits_per_day):
        super().__init__()
        self.token = token
        self.repo_url = repo_url
        self.selected_dates = selected_dates
        self.commits_per_day = commits_per_day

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
            
            with open("contribution.txt", "a") as f:
                f.write("Project initialized\n")
            
            subprocess.run(["git", "add", "."], check=True)
            subprocess.run(["git", "config", "user.name", "Public Contributor"], check=True)
            subprocess.run(["git", "config", "user.email", "contributor@example.com"], check=True)

            total_commits = len(self.selected_dates) * self.commits_per_day
            current_commit = 0

            for date_str in self.selected_dates:
                for i in range(self.commits_per_day):
                    if self.isInterruptionRequested():
                        self.finished.emit(False, "Process cancelled.")
                        return

                    # Random time
                    hour = random.randint(9, 20)
                    minute = random.randint(0, 59)
                    second = random.randint(0, 59)
                    date_obj = f"{date_str} {hour:02d}:{minute:02d}:{second:02d}"
                    
                    with open("contribution.txt", "a") as f:
                        f.write(f"Commit on {date_obj}\n")
                    
                    subprocess.run(["git", "add", "."], check=True)
                    env = os.environ.copy()
                    env["GIT_AUTHOR_DATE"] = date_obj
                    env["GIT_COMMITTER_DATE"] = date_obj
                    
                    subprocess.run(["git", "commit", "-m", f"Contribution on {date_str}"], 
                                   env=env, check=True, capture_output=True)
                    
                    current_commit += 1
                    self.progress.emit(int((current_commit / total_commits) * 100))
                    self.status.emit(f"Committing: {date_str} ({i+1}/{self.commits_per_day})")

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

# --- UI Components ---
class GridCell(QFrame):
    def __init__(self, date_str, parent=None):
        super().__init__(parent)
        self.setObjectName("gridCell")
        self.date_str = date_str
        self.selected = False
        self.setFixedSize(15, 15)
        self.update_color()
        self.setToolTip(date_str)

    def update_color(self):
        color = "#2ea043" if self.selected else "#161b22"
        self.setStyleSheet(f"background-color: {color}; border: 1px solid #30363d;")

    def mousePressEvent(self, event):
        self.selected = not self.selected
        self.update_color()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Public Contribution Pro")
        self.setMinimumSize(1000, 600)
        self.setStyleSheet(DARK_STYLE)
        
        self.cells = []
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Header
        header = QLabel("Public Contribution Pro")
        header.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        header.setStyleSheet("color: #58a6ff; margin-bottom: 10px;")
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
        self.grid_layout.setSpacing(3)
        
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
        text_layout.addWidget(QLabel("Type text to render on the grid (experimental):"))
        self.text_input_pattern = QLineEdit()
        self.text_input_pattern.setPlaceholderText("Enter text (A-Z, 0-9)")
        text_layout.addWidget(self.text_input_pattern)
        
        render_btn = QPushButton("Render Text to Grid")
        render_btn.clicked.connect(self.render_text)
        text_layout.addWidget(render_btn)
        text_layout.addStretch()
        tabs.addTab(text_tab, "Text to Pattern")

        # Tab 3: Settings & Execution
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

        settings_layout.addStretch()

        self.run_btn = QPushButton("Start Generating Contributions")
        self.run_btn.setObjectName("primaryButton")
        self.run_btn.clicked.connect(self.start_process)
        settings_layout.addWidget(self.run_btn)

        self.progress_bar = QProgressBar()
        settings_layout.addWidget(self.progress_bar)

        self.status_label = QLabel("Ready")
        settings_layout.addWidget(self.status_label)

        tabs.addTab(settings_tab, "Execution")

    def clear_grid(self):
        for cell in self.cells:
            cell.selected = False
            cell.update_color()

    def random_pattern(self):
        for cell in self.cells:
            cell.selected = random.random() > 0.7
            cell.update_color()

    def render_text(self):
        text = self.text_input_pattern.text().upper()
        if not text: return
        self.clear_grid()
        
        # Very basic 3x5 font map for demo
        font = {
            'A': [(0,1), (0,2), (1,0), (1,3), (2,0), (2,1), (2,2), (2,3), (3,0), (3,3), (4,0), (4,3)],
            'B': [(0,0), (0,1), (0,2), (1,0), (1,3), (2,0), (2,1), (2,2), (3,0), (3,3), (4,0), (4,1), (4,2)],
            'C': [(0,1), (0,2), (1,0), (1,3), (2,0), (3,0), (3,3), (4,1), (4,2)],
            'H': [(0,0), (0,3), (1,0), (1,3), (2,0), (2,1), (2,2), (2,3), (3,0), (3,3), (4,0), (4,3)],
            'I': [(0,0), (0,1), (0,2), (1,1), (2,1), (3,1), (4,0), (4,1), (4,2)],
            'L': [(0,0), (1,0), (2,0), (3,0), (4,0), (4,1), (4,2), (4,3)],
            'O': [(0,1), (0,2), (1,0), (1,3), (2,0), (2,3), (3,0), (3,3), (4,1), (4,2)],
        }
        
        offset = 2
        for char in text:
            if char in font:
                pixels = font[char]
                for r, c in pixels:
                    # Map to grid: r is row (0-6), c is column
                    idx = (offset + c) * 7 + (r + 1)
                    if idx < len(self.cells):
                        self.cells[idx].selected = True
                        self.cells[idx].update_color()
                offset += 5 # Space between letters
            else:
                offset += 2 # Space for unknown char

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
        self.worker = CommitWorker(token, repo, selected_dates, self.commit_count.value())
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
