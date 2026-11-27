from typing import Tuple
import drawsvg as draw
from drawsvg import Drawing
import numpy as np
from numpy import sin, cos

from coords import homoToNorm, normToHomo
from graphObjects import Vertex, Edge, Node, Sequence, TransformationMatrix
from graphs import calculateMaxSequenceLength, calculateTreeDepth, condenseTree, sequenceAsEdges

def shift(x,y):
    return np.array([
        [1, 0, 0],
        [0, 1, 0],
        [x, y, 1]
    ])

def scale(x,y):
    return np.array([
        [x,0,0],
        [0,y,0],
        [0,0,1]
    ])

def rotate(ang): 
    return np.array([
        [ cos(ang), sin(ang), 0],
        [-sin(ang), cos(ang), 0],
        [        0,        0, 1]
    ])

def scaleUniform(s):
    return scale(s,s)

def separateXf(xf: TransformationMatrix):
    '''
        Decomposes a transformation matrix into scale, rotation and transpose matrices
    '''

    xf = xf.copy() / xf[2,2] # Normalize to make homogenous easier

    t = shift(xf[2,0], xf[2,1])
    xf[2,0] = 0
    xf[2,1] = 0

    s = []
    r = []

    return s, r, t

def colorToHex(color: Tuple[float, float, float]):
    r = int(color[0] * 255) * 256 * 256
    g = int(color[1] * 255) * 256
    b = int(color[2] * 255)

    string = hex(r + g + b)[2:]

    return '#' + string.zfill(6)

def vertIdxToCoord(vertex: Vertex, vertexCoords):
    coords = vertexCoords[int(vertex)]
    return np.array(coords)

def vectLine(start: np.ndarray, end: np.ndarray, **kwargs):
    s = homoToNorm(start)
    e = homoToNorm(end)
    return draw.Line(s[0], s[1], e[0], e[1], **kwargs)

def vectRect(start: np.ndarray, end: np.ndarray, **kwargs):
    s = homoToNorm(start)
    e = homoToNorm(end)
    return draw.Rectangle(s[0], s[1], e[0]-s[0], e[1]-s[1], **kwargs)

def vectCircle(center: np.ndarray, radius, **kwargs):
    c = homoToNorm(center)
    return draw.Circle(c[0], c[1], radius, **kwargs)

def drawArrow(d: Drawing, start, end, xf = np.eye(3), color = (1,0,0), stroke_width=0.05):
    diff = end - start

    # Fix the arrow size to stroke width
    nDiff = diff / np.linalg.norm(diff)

    start = normToHomo(start)
    end = normToHomo(end)
    
    xfLine = np.array([
        [ diff[0], diff[1], 0],
        [-diff[1], diff[0], 0],
        [start[0], start[1], 1]
    ]) @ xf

    # Rotate arrow
    xfArrow = np.array([
        [ nDiff[0], nDiff[1], 0],
        [-nDiff[1], nDiff[0], 0],
        [        0,        0, 1]
    ])

    xfArrow @= scaleUniform(stroke_width * 2)

    # Move the arrow to the middle of the line
    xfArrow @= shift(
        (start[0] + end[0])/2,
        (start[1] + end[1])/2
    )

    # Move arrow to proper place
    xfArrow @= xf

    lineArgs = {
        "stroke": colorToHex(color),
        "stroke_width": stroke_width
    }

    d.append(vectLine([0,0,1] @ xfLine, [1,0,1] @ xfLine, **lineArgs))

    lineArgs['stroke_width'] = stroke_width / 2
    d.append(vectLine([-0.5, 1, 1] @ xfArrow, [0.5, 0, 1] @ xfArrow, **lineArgs))
    d.append(vectLine([-0.5,-1, 1] @ xfArrow, [0.5, 0, 1] @ xfArrow, **lineArgs))

def drawBrace(d: Drawing, xf: TransformationMatrix = np.eye(3), **kwargs):
    path = draw.Path(fill="none", **kwargs)

    points = [
        [  0,   1, 1],
        [  0, 0.6, 1],
        [  0, 0.5, 1],
        [0.1, 0.5, 1],
        [0.4, 0.5, 1],
        [0.5, 0.5, 1],
        [0.5, 0.4, 1],
        [0.5,   0, 1],
        [0.5, 0.4, 1],
        [0.5, 0.5, 1],
        [0.6, 0.5, 1],
        [0.9, 0.5, 1],
        [  1, 0.5, 1],
        [  1, 0.6, 1],
        [  1,   1, 1]
    ]

    # Move points to their transformed locations
    points @= xf

    p = []
    for point in reversed(points):
        pointCart = homoToNorm(point)
        p.append(pointCart[1])
        p.append(pointCart[0])

    (path
        .M(p.pop(), p.pop())
        .L(p.pop(), p.pop())
        .Q(p.pop(),p.pop(),p.pop(),p.pop())
        .L(p.pop(),p.pop())
        .Q(p.pop(),p.pop(),p.pop(),p.pop())
        .L(p.pop(),p.pop())
        .L(p.pop(),p.pop())
        .Q(p.pop(),p.pop(),p.pop(),p.pop())
        .L(p.pop(),p.pop())
        .Q(p.pop(),p.pop(),p.pop(),p.pop())
        .L(p.pop(),p.pop())
    )

    d.append(path)

    

def drawSequence(d: Drawing, sequence: Sequence, vertexCoords, maxSequenceLength: int, xf: np.ndarray = np.eye(3)):
    startColor = np.array([1,0,0])
    endColor = np.array([0,0,1])

    for i, edge in enumerate(sequenceAsEdges(sequence)):
        progress = float(i) / float(maxSequenceLength)
        color = startColor * (1-progress) + endColor * progress

        start, end = edge
        start = vertIdxToCoord(start, vertexCoords)
        end = vertIdxToCoord(end, vertexCoords)
        
        drawArrow(d, start, end, xf, color=color)

    for i, vertex in enumerate(vertexCoords):
        v = normToHomo(vertex)
        if(i == sequence[0]):
            d.append(vectCircle(v @ xf, 0.09, fill=colorToHex(startColor)))
        # if(i == sequence[-1]):
        #     d.append(vectCircle(v @ xf, 0.09, fill=colorToHex(endColor)))

        d.append(vectCircle(v @ xf, 0.05, fill='#000000'))

class HouseTreeDiagram:
    def __init__(self, houseTree: Node, vertexCoords):
        self.__vertexCoords = vertexCoords
        self.__houseTree = houseTree
        self.__maxSequenceLength = calculateMaxSequenceLength(houseTree)

    def draw(self, drawing: Drawing, xf: TransformationMatrix = np.eye(3)):
        self.__drawTree(drawing, self.__houseTree, xf)

    def __drawTree(self, d: Drawing, tree: Node, xf):
        xfM = xf

        # Don't draw this node if its the root
        if(len(tree[0]) > 0):
            if(len(tree[1])):
                drawBrace(d,
                    scale(tree[2]-0.2, 0.3) @ shift(0.1, 1.5) @ xf,
                    stroke_width = 0.03,
                    stroke = "#000000"
                )

            # d.append(vectLine([0.1,1.5,1] @ xf, [tree[2]-0.1, 1.5, 1] @ xf, stroke="#000000", stroke_width="0.015"))
            # d.append(vectLine([0.1,1.8,1] @ xf, [0.1, 1.5, 1] @ xf, stroke="#000000", stroke_width="0.015"))
            # d.append(vectLine([tree[2]-0.1,1.8,1] @ xf, [tree[2]-0.1, 1.5, 1] @ xf, stroke="#000000", stroke_width="0.015"))
            # d.append(vectRect([0,0,1] @ xf, [tree[2], 1.8, 1] @ xf, stroke="#000000", stroke_width="0.01", fill="none"))
            drawSequence(d, tree[0], self.__vertexCoords, self.__maxSequenceLength, shift((tree[2] - 1)/2,0) @ xf)

            # Only shift down if this node has been drawn
            shiftRow = shift(0, 1.8)
            xfM = shiftRow @ xf

        for child in tree[1]:
            self.__drawTree(d, child, xfM)

            # Shift the next child right by however many leafs are on its branch
            xfM = xfM @ shift(child[2], 0)

    