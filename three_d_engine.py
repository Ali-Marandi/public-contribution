import moderngl
import numpy as np
from PyQt6.QtOpenGLWidgets import QOpenGLWidget
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QOpenGLVersionProfile, QSurfaceFormat

class ThreeDContributionWidget(QOpenGLWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(600, 400)
        self.ctx = None
        self.prog = None
        self.vbo = None
        self.vao = None
        self.rotation = 0.0
        
        # Set OpenGL format
        fmt = QSurfaceFormat()
        fmt.setVersion(3, 3)
        fmt.setProfile(QSurfaceFormat.OpenGLContextProfile.CoreProfile)
        self.setFormat(fmt)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update)
        self.timer.start(16) # ~60 FPS

    def initializeGL(self):
        self.ctx = moderngl.create_context(require=330)
        
        # Basic shader for a colored triangle
        vertex_shader_code = """
        #version 330 core
        in vec2 in_vert;
        void main() {
            gl_Position = vec4(in_vert, 0.0, 1.0);
        }
        """
        fragment_shader_code = """
        #version 330 core
        out vec4 fragColor;
        void main() {
            fragColor = vec4(0.2, 0.7, 0.3, 1.0); // Green color
        }
        """
        
        self.prog = self.ctx.program(
            vertex_shader=vertex_shader_code,
            fragment_shader=fragment_shader_code,
        )

        # Create a simple triangle
        vertices = np.array([
            -0.6, -0.6,
             0.6, -0.6,
             0.0,  0.6,
        ], dtype=\'f4\')

        self.vbo = self.ctx.buffer(vertices.tobytes())
        self.vao = self.ctx.vertex_array(self.prog, [(self.vbo, \'2f\', \'in_vert\')])

    def paintGL(self):
        self.ctx.clear(0.01, 0.01, 0.01, 1.0) # Dark background
        self.vao.render(moderngl.TRIANGLES)

    def resizeGL(self, width, height):
        self.ctx.viewport = (0, 0, width, height)

# Example usage (for testing purposes, not part of the main app yet)
if __name__ == '__main__':
    import sys
    from PyQt6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    window = ThreeDContributionWidget()
    window.show()
    sys.exit(app.exec())
