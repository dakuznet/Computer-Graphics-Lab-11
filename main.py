import math
import numpy as np
import glfw
from OpenGL.GL import *
from gradient import GradientShape, VERT_GRADIENT, FRAG_GRADIENT  # пункт 4
from uniform import UniformShape, VERT_UNIFORM, FRAG_UNIFORM      # пункт 3

# шейдеры
VERT = """
#version 330 core
layout (location = 0) in vec2 pos;      // атрибут 0: координаты вершины
void main()
{
    gl_Position = vec4(pos, 0.0, 1.0);  // координаты уже в NDC
}
"""

def frag_constant(r, g, b):
    return f"""
    #version 330 core
    out vec4 outColor;
    void main()
    {{
        outColor = vec4({r:.2f}, {g:.2f}, {b:.2f}, 1.0);
    }}
    """

# сборка шейдеров
def compile_shader(src, kind):
    sh = glCreateShader(kind)
    glShaderSource(sh, src)
    glCompileShader(sh)
    if not glGetShaderiv(sh, GL_COMPILE_STATUS):
        raise RuntimeError(glGetShaderInfoLog(sh).decode())
    return sh

def make_program(frag_src, vert_src=VERT):
    prog = glCreateProgram()
    glAttachShader(prog, compile_shader(vert_src, GL_VERTEX_SHADER))
    glAttachShader(prog, compile_shader(frag_src, GL_FRAGMENT_SHADER))
    glLinkProgram(prog)
    if not glGetProgramiv(prog, GL_LINK_STATUS):
        raise RuntimeError(glGetProgramInfoLog(prog).decode())
    return prog

# геометрические фигуры
def quad_geometry():
    x0, y0, x1, y1 = -0.95, -0.45, -0.35, 0.45
    verts = [x0, y0,  x1, y0,  x1, y1,
             x0, y0,  x1, y1,  x0, y1]
    return verts, GL_TRIANGLES

def fan_geometry():
    ax, ay, r = 0.0, -0.55, 0.80
    verts = [ax, ay]
    for deg in (65, 77.5, 90, 102.5, 115):
        a = math.radians(deg)
        verts += [ax + r * math.cos(a), ay + r * math.sin(a)]
    return verts, GL_TRIANGLE_FAN

def pentagon_geometry():
    cx, cy, r = 0.70, -0.05, 0.45
    aspect = 540 / 960   # окно не квадратное, иначе пятиугольник растянется
    verts = []
    for k in range(5):
        a = math.radians(90 + k * 72)
        verts += [cx + r * math.cos(a) * aspect, cy + r * math.sin(a)]
    return verts, GL_TRIANGLE_FAN

# vao + vbo
class Shape:
    def __init__(self, name, verts, mode, program):
        self.name, self.mode, self.program = name, mode, program
        self.count = len(verts) // 2
        data = np.array(verts, dtype=np.float32)

        self.vao = glGenVertexArrays(1)
        self.vbo = glGenBuffers(1)
        glBindVertexArray(self.vao)
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)
        glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, 0, None)
        glEnableVertexAttribArray(0)
        glBindVertexArray(0)

    def draw(self):
        glUseProgram(self.program)
        glBindVertexArray(self.vao)
        glDrawArrays(self.mode, 0, self.count)
        glBindVertexArray(0)

    def release(self):
        glDeleteBuffers(1, [self.vbo])
        glDeleteVertexArrays(1, [self.vao])

def main():
    if not glfw.init():
        raise RuntimeError("glfw.init failed")
    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
    win = glfw.create_window(960, 540, "Lab 11 (keys 2 / 3 / 4)",
                             None, None)
    if not win:
        glfw.terminate(); raise RuntimeError("window failed")
    glfw.make_context_current(win)
    fw, fh = glfw.get_framebuffer_size(win)
    glViewport(0, 0, fw, fh)

    def on_resize(win, w, h):
        glViewport(0, 0, w, h)
    glfw.set_framebuffer_size_callback(win, on_resize)

    # пункт 2: цвет - константа в шейдере
    flat = [
        Shape("quad",     *quad_geometry(),     make_program(frag_constant(0.90, 0.20, 0.20))),
        Shape("fan",      *fan_geometry(),      make_program(frag_constant(0.20, 0.80, 0.30))),
        Shape("pentagon", *pentagon_geometry(), make_program(frag_constant(0.25, 0.45, 0.90))),
    ]

    # пункт 3: плоский цвет через uniform из основной программы
    uni_prog = make_program(FRAG_UNIFORM, VERT_UNIFORM)
    uniform = [
        UniformShape("quad",     *quad_geometry(),     uni_prog),
        UniformShape("fan",      *fan_geometry(),      uni_prog),
        UniformShape("pentagon", *pentagon_geometry(), uni_prog),
    ]

    # пункт 4: градиент, у каждой вершины свой цвет
    grad_prog = make_program(FRAG_GRADIENT, VERT_GRADIENT)
    gradient = [
        GradientShape("quad",     *quad_geometry(),     grad_prog),
        GradientShape("fan",      *fan_geometry(),      grad_prog),
        GradientShape("pentagon", *pentagon_geometry(), grad_prog),
    ]

    # клавиши 2 / 3 / 4 переключают режим
    modes = {glfw.KEY_2: flat, glfw.KEY_3: uniform, glfw.KEY_4: gradient}
    current = [gradient]

    def on_key(win, key, scancode, action, mods):
        if action == glfw.PRESS and key in modes:
            current[0] = modes[key]
    glfw.set_key_callback(win, on_key)

    glClearColor(0.06, 0.06, 0.09, 1.0)
    while not glfw.window_should_close(win):
        glfw.poll_events()
        glClear(GL_COLOR_BUFFER_BIT)
        for s in current[0]:
            s.draw()
        glfw.swap_buffers(win)

    for s in flat + uniform + gradient:
        s.release()
    glfw.terminate()

if __name__ == "__main__":
    main()