# geometry.py
import math


class Point:
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Point({self.x}, {self.y})"

    def translate(self, dp: 'Point') -> 'Point':
        return Point(self.x + dp.x, self.y + dp.y)

    def difference(self, p: 'Point') -> 'Point':
        return Point(self.x - p.x, self.y - p.y)

    def distance(self, other: 'Point') -> float:
        return math.hypot(self.x - other.x, self.y - other.y)


class Rectangle:
    def __init__(self, x: int, y: int, width: int, height: int):
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    def __repr__(self):
        return f"Rectangle({self.x}, {self.y}, {self.width}, {self.height})"

    def contains(self, point: Point) -> bool:
        return (self.x <= point.x <= self.x + self.width and
                self.y <= point.y <= self.y + self.height)


class GeometryUtil:
    @staticmethod
    def distanceFromPoint(point1: Point, point2: Point) -> float:
        return point1.distance(point2)

    @staticmethod
    def distanceFromLineSegment(s: Point, e: Point, p: Point) -> float:
        seg = Point(e.x - s.x, e.y - s.y)
        len2 = seg.x * seg.x + seg.y * seg.y
        if len2 == 0:
            return GeometryUtil.distanceFromPoint(s, p)
        t = max(0, min(1, ((p.x - s.x) * seg.x + (p.y - s.y) * seg.y) / len2))
        proj = Point(s.x + t * seg.x, s.y + t * seg.y)
        return GeometryUtil.distanceFromPoint(p, proj)

    @staticmethod
    def lineSegmentsIntersect(a1: Point, a2: Point, b1: Point, b2: Point) -> bool:
        def ccw(A, B, C):
            return (C.y - A.y) * (B.x - A.x) > (B.y - A.y) * (C.x - A.x)
        return (ccw(a1, b1, b2) != ccw(a2, b1, b2) and
                ccw(a1, a2, b1) != ccw(a1, a2, b2))
