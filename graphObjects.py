from typing import List, Tuple

class InvalidSequenceException(Exception):
    pass

type Vertex = int
type Sequence = List[Vertex]
type Edge = Tuple[Vertex, Vertex]

type Node[T] = Tuple[T, List[Node[T]], int|None]

class HouseSignal(Exception):
    pass

class HouseComplete(HouseSignal):
    pass

class HouseImpossible(HouseSignal):
    pass