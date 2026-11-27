from typing import List, Tuple

import numpy as np

class InvalidSequenceException(Exception):
    pass

type Vertex = int
type Sequence = List[Vertex]
type Edge = Tuple[Vertex, Vertex]

type Node[T] = Tuple[T, List[Node[T]], int|None]

type TransformationMatrix = np.ndarray

class HouseSignal(Exception):
    pass

class HouseComplete(HouseSignal):
    pass

class HouseImpossible(HouseSignal):
    pass