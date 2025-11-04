from enum import Enum
from dataclasses import dataclass

class Direction(str, Enum):
    UP = "UP"
    DOWN = "DOWN"
    LEFT = "LEFT"
    RIGHT = "RIGHT"

@dataclass
class Point:
    x: int
    y: int

@dataclass
class Snake:
    body: list[Point]
    direction: Direction

@dataclass
class Food:
    position: Point

@dataclass
class Board:
    width: int
    height: int
