from typing import Generator, Iterable, List

from graphObjects import Edge, HouseComplete, HouseImpossible, InvalidSequenceException, Node, Sequence

def sequenceAsEdges(sequence: Sequence, throw: bool = False) -> Generator[Edge, None, None]:
    if(len(sequence) < 2):
        if(throw): raise InvalidSequenceException(f"Sequence length required to be minimum 2, got {len(sequence)}")
        else: return []

    return ((sequence[i],sequence[i+1]) for i in range(len(sequence) - 1))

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

def generateTree(validEdges: List[Edge], roots = [0,1]) -> Node[Sequence]:
    leafs = 0
    children: List[Node[Sequence]] = []
    for root in roots:
        try:
            newChild = extendSequenceRecurse([root], validEdges)
            children.append(newChild)
            leafs += newChild[2]
        except HouseImpossible:
            pass

    return ([], children, leafs)

def condenseTree(tree: Node):
    '''
        Dissolves all nodes with single child
    '''

    condensedChildren = []
    for child in tree[1]:
        condensedChildren.append(condenseTree(child))

    if(len(condensedChildren) == 1):
        return condensedChildren[0]
    else:
        return [tree[0], condensedChildren, tree[2]]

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

def calculateTreeDepth(tree: Node) -> int:
    max = 0

    for subTree in tree[1]:
        subTreeLength = calculateTreeDepth(subTree)
        if subTreeLength > max: max = subTreeLength

    return max + 1

def calculateMaxSequenceLength(tree: Node) -> int:
    max = len(tree[0])

    for subTree in tree[1]:
        subTreeMax = calculateMaxSequenceLength(subTree)
        if subTreeMax > max: max = subTreeMax

    return max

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

def checkTree(node: Node[Sequence], edges: List[Edge]):
    # Check that the current node is valid
    if(not checkSequence(node[0], edges)): return False

    # Check that all children are valid
    for child in node[1]:
        if(not checkTree(child, edges)): return False
    
    return True