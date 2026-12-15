import numpy as np
from OpenGL.GL import *

VERT_GRADIENT = """
#version 330 core
layout (location = 0) in vec2 pos;    // атрибут 0: координаты
layout (location = 1) in vec3 color;  // атрибут 1: цвет вершины
out vec3 vColor;
void main()
{
    gl_Position = vec4(pos, 0.0, 1.0);
    vColor = color;                   // передаём цвет дальше
}
"""

FRAG_GRADIENT = """
#version 330 core
in vec3 vColor;                       // цвет уже интерполирован
out vec4 outColor;
void main()
{
    outColor = vec4(vColor, 1.0);
}
"""

R, G, B = (1, 0, 0), (0, 1, 0), (0, 0, 1)
Y, C, M, W = (1, 1, 0), (0, 1, 1), (1, 0, 1), (1, 1, 1)

COLORS = {
    "quad":     [R, G, B,  R, B, Y],   
    "fan":      [W, R, Y, G, C, B],    
    "pentagon": [R, Y, G, C, M],
}


class GradientShape:
    def __init__(self, name, verts, mode, program):
        self.mode, self.program = mode, program
        self.count = len(verts) // 2
        pos = np.array(verts, dtype=np.float32)
        col = np.array(COLORS[name], dtype=np.float32)

        self.vao = glGenVertexArrays(1)
        glBindVertexArray(self.vao)
        self.vbos = glGenBuffers(2)


        glBindBuffer(GL_ARRAY_BUFFER, self.vbos[0])
        glBufferData(GL_ARRAY_BUFFER, pos.nbytes, pos, GL_STATIC_DRAW)
        glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, 0, None)
        glEnableVertexAttribArray(0)

        glBindBuffer(GL_ARRAY_BUFFER, self.vbos[1])
        glBufferData(GL_ARRAY_BUFFER, col.nbytes, col, GL_STATIC_DRAW)
        glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, 0, None)
        glEnableVertexAttribArray(1)

        glBindVertexArray(0)

    def draw(self):
        glUseProgram(self.program)
        glBindVertexArray(self.vao)
        glDrawArrays(self.mode, 0, self.count)
        glBindVertexArray(0)

    def release(self):
        glDeleteBuffers(2, self.vbos)
        glDeleteVertexArrays(1, [self.vao])