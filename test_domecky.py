from domecky import *
import pytest

from graphObjects import InvalidSequenceException, Node, Sequence
from graphics import colorToHex, rotate, scale, separateXf
from graphs import calculateTreeWeights, checkSequence, checkTree, condenseTree, edgeDiff, extendSequence, extendSequenceRecurse, getNextEdgeOptions, sequenceAsEdges

_vertices = [
    [0.1, 1.3], # 0
    [0.9, 1.3], # 1
    [0.5, 0.9], # 2
    [0.1, 0.5], # 3
    [0.9, 0.5], # 4
    [0.5, 0.1]  # 5
]

# Edge vertices sorted by index
__edges = [
    [0,1],
    [0,2],
    [0,3],
    [1,2],
    [1,4],
    [2,3],
    [2,4],
    [3,4],
    [3,5],
    [4,5]
]

def testSeqGood():
    seq = [0,1,4,3,5,4,2,0,3,2,1]
    assert checkSequence(seq, __edges)

def testSeqBad():
    seq = [0,1,0,1]
    assert checkSequence(seq, __edges) == False

def testSeqRepetition():
    seq = [0,1,1,2,3]
    assert checkSequence(seq, __edges) == False

def testSeqShort():
    seq = [2]
    assert checkSequence(seq, __edges)

def testSeqShortBad():
    seq = [0,-5]
    assert checkSequence(seq, __edges) == False

def testSeqAsEdges():
    seq = [0,1,2]
    edges = [(0,1), (1,2)]

    assert list(sequenceAsEdges(seq)) == edges

def testSeqAsEdgesShort():
    seq = [0]
    edges = []

    assert list(sequenceAsEdges(seq)) == edges

def testSeqAsEdgesShortRaise():
    seq = [0]

    with pytest.raises(InvalidSequenceException):
        sequenceAsEdges(seq, True)

def testNextEdgesFromVertex():
    base = [0]
    available = [(0,1), (0,2), (0,3)]

    assert sorted(available) == sorted(list(getNextEdgeOptions(base, __edges)))

def testNextEdges():
    base = [0,1]
    available = [(1,2), (1,4)]

    assert sorted(available) == sorted(list(getNextEdgeOptions(base, __edges)))

def testSeqExtentions():
    seq = [0,1,2]
    available = [[0,1,2,0], [0,1,2,3], [0,1,2,4]]

    assert sorted(available) == sorted(list(extendSequence(seq, __edges)))

def testAllExtentionsValid():
    seq = [0,1,2]
    for extention in extendSequence(seq, __edges):
        assert checkSequence(extention, __edges)

def testCompletedSequenceIsLeaf():
    seq = [0,1,4,3,5,4,2,0,3,2,1]

    assert extendSequenceRecurse(seq, __edges) == (seq, [], 1)

def testEdgeDiff():
    all = [
        [0,1],
        [0,2],
        [0,3],
        [1,2]
    ]

    used = [
        [0,1],
        [1,2]
    ]

    available = [
        [0,2],
        [0,3]
    ]

    assert sorted(available) == sorted(list(edgeDiff(all, used)))

def testGeneratedSequencesValid():
        assert checkTree(generateTree(__edges), __edges)

def testColorToHex():
    c = (1, 0, 0)
    cs = "#ff0000"

    assert colorToHex(c) == cs

def testColorToHex2():
    c = (1, 0, 0.5)
    cs = "#ff007f"

    assert colorToHex(c) == cs

def testColorToHex3():
    c = (0, 0, 1)
    cs = "#0000ff"

    assert colorToHex(c) == cs

def testCalcTreeWeights():
    tree: Node[Sequence] = [[1], [
        [[1,2], [
            [[1,2,3], [], None]
        ], None],
        [[1,3], [
            [[1,3,4], [
                [[1,3,4,5], [], None],
                [[1,3,4,2], [], None]
            ], None]
        ], None]
    ], None]

    calculateTreeWeights(tree)

    assert tree[1][0][1][0][2] == 1
    assert tree[1][0][2] == 1
    assert tree[1][1][2] == 2
    assert tree[2] == 3

def testCondeseTree():
    tree: Node[Sequence] = [[0], [
        [[1], [
            [[2], [], 1]
        ], 1],
        [[3], [
            [[4], [
                [[5], [], 1],
                [[6], [], 1]
            ], 2]
        ], 2]
    ], 3]

    condesedTree: Node[Sequence] = [[0], [
        [[2], [], 1],
        [[4], [
            [[5], [], 1],
            [[6], [], 1]
        ], 2]
    ], 3]

    assert condenseTree(tree) == condesedTree

def testSeparateXf():
    s = scale(2,3)
    r = rotate(30)
    t = shift(-1, 2)

    s2, r2, t2 = separateXf(s @ r @ t)

    assert s == s2
    assert r == r2
    assert t == t2