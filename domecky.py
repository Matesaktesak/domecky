import numpy as np
from typing import Generator, Iterable, List, Literal, Tuple
import drawsvg as draw

from graphObjects import HouseComplete, HouseImpossible, Vertex, Sequence, Edge, Node, InvalidSequenceException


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

vertices = [
    [0.1, 1.3], # 0
    [0.9, 1.3], # 1
    [0.1, 0.5], # 2
    [0.9, 0.5], # 3
    [0.5, 0.1]  # 4
]

# Edge vertices sorted by index
edges = [
    [0,1],
    [0,3],
    [0,2],
    [1,2],
    [1,3],
    [2,3],
    [2,4],
    [3,4]
]

def edgeDiff(available: List[Edge], used: Iterable[Edge]) -> List[Edge]:
    all = available.copy()

    for edge in used:
        a, b = edge

        if(a > b): a,b = b,a

        for i, option in enumerate(all):
            oa, ob = option

            # Here we dont care about direction
            if((oa == a and ob == b) or (oa == b and ob == a)):
                all.pop(i)

    return all

def getNextEdgeOptions(sequence: Sequence, availableEdges: List[Edge]):
    options = availableEdges.copy()
    if(len(sequence) == 0): return options
    elif(len(sequence) == 1):
        a = None
        b = sequence[0]
    else: a,b = sequence[-2:]

    for option in options:
        if(b == option[0] and a != option[1]):
            yield (option[0], option[1])
        if(b == option[1] and a != option[0]):
            yield (option[1], option[0])

def extendSequence(seq: Sequence, edges: List[Edge]):
    currentEdges = list(sequenceAsEdges(seq))
    availableEdges = edgeDiff(edges, currentEdges)

    # There are no empty edges, the house has already been completed
    if(len(availableEdges) == 0): raise HouseComplete()

    nextEdges = list(getNextEdgeOptions(seq, availableEdges))

    # There are still edges to be completed, but nowhere to go
    if(len(nextEdges) == 0): raise HouseImpossible()

    for next in nextEdges:
        yield [*seq, next[1]]

def extendSequenceRecurse(base: Sequence, edges: List[Edge]) -> Node[Sequence]:
    # Extend the current sequence by one step
    try:
        extendedSequences = extendSequence(base, edges)    

        # Recurse if the house can be further expanded
        leafs = 0
        children = []

        for seq in extendedSequences:
            try:
                newChild = extendSequenceRecurse(seq, edges)
                children.append(newChild)
                leafs += newChild[2]
            except HouseImpossible:
                pass

        if(leafs == 0): raise HouseImpossible()
    
    # if there are no possible extentions, return self as leaf
    except HouseComplete:
        return (base, [], 1)

    return (base, children, leafs)

    

def sequenceAsEdges(sequence: Sequence, throw: bool = False) -> Generator[Edge, None, None]:
    if(len(sequence) < 2):
        if(throw): raise InvalidSequenceException(f"Sequence length required to be minimum 2, got {len(sequence)}")
        else: return []

    return ((sequence[i],sequence[i+1]) for i in range(len(sequence) - 1))

def checkSequence(sequence: Sequence, edges: List[Edge]) -> bool:
    availableEdges = edges.copy()

    try:
        for a,b in sequenceAsEdges(sequence):
            # Sort vertices to simplify comparison
            if(a > b): a, b = b, a

            for edgeOptionIndex, edgeOption in enumerate(availableEdges):
                if(a == edgeOption[0] and b == edgeOption[1]):
                    availableEdges.pop(edgeOptionIndex)
                    break
            else:
                # If we have no edges available, it cannot be valid
                return False

        # If no check tripped, the sequence is ok
        return True
    except InvalidSequenceException:
        return len(sequence) < 2 

def genSequences(edges: List[Edge], roots = [0,1]) -> List[Node[Sequence]]:
    trees: List[Node[Sequence]] = []
    for root in roots:
        try:
            trees.append(extendSequenceRecurse([root], edges))
        except HouseImpossible:
            pass

    return trees

def colorToHex(color: Tuple[float, float, float]):
    r = int(color[0] * 255) * 256 * 256
    g = int(color[1] * 255) * 256
    b = int(color[2] * 255)

    string = hex(r + g + b)[2:]

    return '#' + string

def homoToNorm(vect: np.ndarray):
    return vect[:-1] / vect[-1]

def normToHomo(vect: np.ndarray):
    return np.array([*vect, 1])

def vertIdxToCoord(vertex: Vertex):
    coords = vertices[int(vertex)]
    return np.array(coords)

def vectLine(start: np.ndarray, end: np.ndarray, **kwargs):
    return draw.Line(start[0], start[1], end[0], end[1], **kwargs)

def vectCircle(center: np.ndarray, radius, **kwargs):
    vect = homoToNorm(center)
    return draw.Circle(vect[0], vect[1], radius, **kwargs)

def drawArrow(d: draw.Drawing, edge: Edge, xf = np.eye(3), color = (1,0,0)):
    start, end = edge
    start = vertIdxToCoord(start)
    end = vertIdxToCoord(end)
    
    diff = end - start

    start = normToHomo(start)
    end = normToHomo(end)
    
    xfM = np.array([
        [ diff[0], diff[1], 0],
        [-diff[1], diff[0], 0],
        [start[0],start[1], 1]
    ])

    xfM @= xf

    lineArgs = {
        "stroke": colorToHex(color),
        "stroke_width": "0.03"
    }

    d.append(vectLine([0,0,1] @ xfM, [1,0,1] @ xfM, **lineArgs))

    lineArgs['stroke_width'] = "0.015"
    d.append(vectLine([0.47, 0.06, 1] @ xfM, [0.53, 0, 1] @ xfM, **lineArgs))
    d.append(vectLine([0.47,-0.06, 1] @ xfM, [0.53, 0, 1] @ xfM, **lineArgs))

def drawSequence(d: draw.Drawing, sequence: Sequence, vertices, edges: List[Edge], xf: np.ndarray = np.eye(3)):
    startColor = np.array([1,0,0])
    endColor = np.array([0,0,1])

    for i, edge in enumerate(sequenceAsEdges(sequence)):
        progress = i / len(edges)
        color = startColor * (1 - progress) + endColor * progress
        drawArrow(d, edge, xf, color=color,)

    for i, vertex in enumerate(vertices):
        v = normToHomo(vertex)
        if(i == sequence[0]):
            d.append(vectCircle(v @ xf, 0.05, fill='#FF0000'))

        d.append(vectCircle(v @ xf, 0.03, fill='#000000'))

def checkTree(node: Node[Sequence], edges: List[Edge]):
    # Check that the current node is valid
    if(not checkSequence(node[0], edges)): return False

    # Check that all children are valid
    for child in node[1]:
        if(not checkTree(child, edges)): return False
    
    return True

def calculateTreeWeights(tree: Node):
    '''
        Calculates the number of leafs on given branch.
        Tree weights are inserted IN PLACE!
    '''

    childWeight = 0
    for child in tree[1]:
        calculateTreeWeights(child)
        childWeight += child[2]

    if(childWeight == 0): tree[2] = 1
    else: tree[2] = childWeight

def shift(x,y):
    return np.array([
        [1, 0, 0],
        [0, 1, 0],
        [x, y, 1]
    ])

def drawTree(d: draw.Drawing, tree: Node, xf, vertices, edges):
    d.append(vectLine([0.1,1.5,1] @ xf, [tree[2]-0.1, 1.5, 1] @ xf, stroke="#000000", stroke_width="0.01"))
    drawSequence(d, tree[0], vertices, edges, shift((tree[2] - 1)/2,0) @ xf)

    shiftRow = shift(0, 1.8)
    xfM = shiftRow @ xf

    for child in tree[1]:
        drawTree(d, child, xfM, vertices, edges)
        xfM = xfM @ shift(child[2], 0)

def createPoster(vertices, edges: List[Edge]):
    trees = genSequences(edges)

    totalWidth = 0
    for t in trees: totalWidth += t[2]

    totalHeight = 1.8 * (len(edges) + 1)

    d = draw.Drawing(totalWidth, totalHeight, origin='top-left')
    d.append(draw.Rectangle(0,0,totalWidth, totalHeight, fill="#FFFFFF"))

    xf = np.eye(3)

    for tree in trees:
        drawTree(d, tree, xf, vertices, edges)
        xf = xf @ shift(tree[2], 0)

    d.set_pixel_scale(100)
    d.save_png("test.png")


def main():
    createPoster(vertices, edges)

if __name__ == "__main__":
    main()