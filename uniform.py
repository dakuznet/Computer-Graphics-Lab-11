import numpy as np
from OpenGL.GL import *

VERT_UNIFORM = """
#version 330 core
layout (location = 0) in vec2 pos;    // атрибут 0: координаты
void main()
{
    gl_Position = vec4(pos, 0.0, 1.0);
}
"""

FRAG_UNIFORM = """
#version 330 core
uniform vec3 uColor;                  // цвет задаёт основная программа
out vec4 outColor;
void main()
{
    outColor = vec4(uColor, 1.0);     // один цвет на всю фигуру
}
"""

COLORS = {
    "quad":     (0.95, 0.85, 0.15),  # жёлтый
    "fan":      (0.15, 0.85, 0.90),  # бирюзовый
    "pentagon": (0.65, 0.25, 0.90),  # фиолетовый
}


class UniformShape:
    def __init__(self, name, verts, mode, program):
        self.mode, self.program = mode, program
        self.count = len(verts) // 2
        self.color = COLORS[name]
        self.u_color = glGetUniformLocation(program, "uColor")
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
        glUniform3f(self.u_color, *self.color)
        glBindVertexArray(self.vao)
        glDrawArrays(self.mode, 0, self.count)
        glBindVertexArray(0)

    def release(self):
        glDeleteBuffers(1, [self.vbo])
        glDeleteVertexArrays(1, [self.vao])
