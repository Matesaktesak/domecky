import numpy as np

def homoToNorm(vect: np.ndarray):
    return vect[:-1] / vect[-1]

def normToHomo(vect: np.ndarray):
    return np.array([*vect, 1])
