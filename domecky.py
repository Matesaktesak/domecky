import numpy as np
from typing import List
import drawsvg as draw

from graphObjects import Edge
from graphics import HouseTreeDiagram, drawArrow, drawBrace, shift
from graphs import calculateTreeDepth, condenseTree, generateTree


# vertices = [
#     [0.1, 1.3], # 0
#     [0.9, 1.3], # 1
#     [0.5, 0.9], # 2
#     [0.1, 0.5], # 3
#     [0.9, 0.5], # 4
#     [0.5, 0.1]  # 5
# ]

# # Edge vertices sorted by index
# validEdges = [
#     [0,1],
#     [0,2],
#     [0,3],
#     [1,2],
#     [1,4],
#     [2,3],
#     [2,4],
#     [3,4],
#     [3,5],
#     [4,5]
# ]

_vertices = [
    [0.1, 1.3], # 0
    [0.9, 1.3], # 1
    [0.1, 0.5], # 2
    [0.9, 0.5], # 3
    [0.5, 0.1]  # 4
]

# Edge vertices sorted by index
_edges = [
    [0,1],
    [0,3],
    [0,2],
    [1,2],
    [1,3],
    [2,3],
    [2,4],
    [3,4]
]

def createPoster(vertexCoords, edges: List[Edge]):
    tree = generateTree(edges)
    
    # tree = condenseTree(tree)

    depth = calculateTreeDepth(tree)
    totalHeight = 1.8 * (depth-1) + 2
    totalWidth = tree[2]

    d = draw.Drawing(totalWidth, totalHeight, origin='top-left')
    d.append(draw.Rectangle(0,0,totalWidth, totalHeight, fill="#FFFFFF"))
    d.append(draw.Text("RODOKMEN DOMEČKŮ", x=totalWidth/2, y=2, font_size=1.5, text_anchor="middle"))

    diagram = HouseTreeDiagram(tree, vertexCoords)
    diagram.draw(d, shift(0, 2))

    # drawArrow(d, )

    d.set_pixel_scale(100)
    d.save_png("test.png")


def main():
    createPoster(_vertices, _edges)

if __name__ == "__main__":
    main()