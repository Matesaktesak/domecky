import numpy as np
from typing import List
import drawsvg as draw

from graphObjects import Edge
from graphics import HouseTreeDiagram, shift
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

def createWallpaper(vertexCoords, edges: List[Edge]):
    tree = generateTree(edges, roots=[0,1])
    
    depth = calculateTreeDepth(tree)
    totalHeight = 2.4 * depth + 2
    
    # or tree1, they should be the same
    totalWidth = tree[2] + 2

    print(f"{tree[2]} houses were found.")

    # Setup drawing with a white background
    d = draw.Drawing(
        totalWidth,
        totalHeight,
        origin='top-left',
        font_family='Z003',
    )
    d.append(draw.Rectangle(0,0,totalWidth, totalHeight, fill="#FFFFFF"))

    diagram = HouseTreeDiagram(tree, vertexCoords,graphEdges=edges)
    diagram.draw(d, shift(1, 4))

    for i in range(tree[2]):
        d.append(draw.Text(f"{i+1}", x=i+1.5, y = totalHeight-0.9, font_size=0.3, text_anchor="middle", dominant_baseline="hanging"))

    d.append(draw.Text("RODOKMEN DOMEČKŮ", x=totalWidth/2, y=2, font_size=1.5, text_anchor="middle", dominant_baseline="middle"))

    d.append(draw.Text([
            "Matyáš Levíček © 2026",
            "@matesaktesak",
            "matesak.com",
        ],
        x = totalWidth - 1.3,
        y = 0.9,
        font_size=0.3,
        text_anchor="end",
        dominant_baseline="top"
    ))

    d.set_pixel_scale(100)
    d.save_png("wallpaper.png")

def createPoster(vertexCoords, edges: List[Edge]):
    tree0 = generateTree(edges, roots=[0])
    tree1 = generateTree(edges, roots=[1])
    
    tree0 = condenseTree(tree0)
    tree1 = condenseTree(tree1)

    depth0 = calculateTreeDepth(tree0)
    depth1 = calculateTreeDepth(tree1)
    totalHeight = 2.4 * (depth0 + depth1) + 5
    
    # or tree1, they should be the same
    totalWidth = tree0[2] + 2

    print(f"{tree0[2] + tree1[2]} houses were found.")

    # Setup drawing with a white background
    d = draw.Drawing(
        totalWidth,
        totalHeight,
        origin='top-left',
        font_family='Z003',
    )
    d.append(draw.Rectangle(0,0,totalWidth, totalHeight, fill="#212121"))

    palette = {
        "arrowStart": (1,0,0),
        "arrowEnd": (0,0,1),
        "dot": (1,1,1),
        "skeleton": (0.6,0.6,0.6),
        "brace": (0.8,0.8,0.8)
    }

    diagram0 = HouseTreeDiagram(tree0, vertexCoords, graphEdges=edges, invert=True)
    diagram1 = HouseTreeDiagram(tree1, vertexCoords, graphEdges=edges)
    diagram0.draw(d, shift(1, totalHeight/2 - 1), palette=palette)
    diagram1.draw(d, shift(1, totalHeight/2 + 2), palette=palette)

    for i in range(tree0[2]):
        d.append(draw.Text(f"{i+1}", x=i+1.5, y = 0.9, font_size=0.3, text_anchor="middle", dominant_baseline="hanging", fill="#FFFFFF"))

    for i in range(tree1[2]):
        d.append(draw.Text(f"{i+1 + tree0[2]}", x=i+1.5, y = totalHeight-0.9, font_size=0.3, text_anchor="middle", dominant_baseline="auto", fill="#FFFFFF"))

    d.append(draw.Text(
        "RODOKMEN DOMEČKŮ",
        x=totalWidth/2,
        y=totalHeight/2,
        font_size=1.5,
        text_anchor="middle",
        dominant_baseline="middle",
        fill="#FFFFFF",
    ))
    
    d.append(draw.Text([
            "Diagram zobrazuje všechny způsoby,",
            "jak nakreslit domeček jedním tahem.",
            f"Celkem jich je {tree0[2] + tree1[2]}. Který je váš oblíbený?"
        ],
        x = 1.3,
        y = totalHeight/2,
        font_size=0.3,
        dominant_baseline="middle",
        fill="#FFFFFF"
    ))

    d.append(draw.Text([
            "Matyáš Levíček © 2026",
            "@matesaktesak",
            "matesak.com",
        ],
        x = totalWidth - 1.3,
        y = totalHeight/2,
        font_size=0.3,
        text_anchor="end",
        dominant_baseline="middle",
        fill="#FFFFFF"
    ))

    d.set_pixel_scale(100)
    d.save_png("poster.png")


def main():
    createPoster(_vertices, _edges)
    createWallpaper(_vertices, _edges)

if __name__ == "__main__":
    main()