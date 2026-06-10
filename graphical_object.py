# graphical_object.py
from abc import ABC, abstractmethod
from typing import List, Optional
from geometry import Point, Rectangle, GeometryUtil
from renderer import Renderer
import math


class GraphicalObjectListener(ABC):
    @abstractmethod
    def graphicalObjectChanged(self, go: 'GraphicalObject'):
        pass

    @abstractmethod
    def graphicalObjectSelectionChanged(self, go: 'GraphicalObject'):
        pass


class GraphicalObject(ABC):
    @abstractmethod
    def getShapeID(self) -> str:
        pass

    @abstractmethod
    def save(self, rows: List[str]):
        pass

    @abstractmethod
    def load(self, stack: List['GraphicalObject'], data: str):
        pass

    @abstractmethod
    def isSelected(self) -> bool:
        pass

    @abstractmethod
    def setSelected(self, selected: bool):
        pass

    @abstractmethod
    def getNumberOfHotPoints(self) -> int:
        pass

    @abstractmethod
    def getHotPoint(self, index: int) -> Point:
        pass

    @abstractmethod
    def setHotPoint(self, index: int, point: Point):
        pass

    @abstractmethod
    def isHotPointSelected(self, index: int) -> bool:
        pass

    @abstractmethod
    def setHotPointSelected(self, index: int, selected: bool):
        pass

    @abstractmethod
    def getHotPointDistance(self, index: int, mouse_point: Point) -> float:
        pass

    @abstractmethod
    def translate(self, delta: Point):
        pass

    @abstractmethod
    def getBoundingBox(self) -> Rectangle:
        pass

    @abstractmethod
    def selectionDistance(self, mouse_point: Point) -> float:
        pass

    @abstractmethod
    def addGraphicalObjectListener(self, l: GraphicalObjectListener):
        pass

    @abstractmethod
    def removeGraphicalObjectListener(self, l: GraphicalObjectListener):
        pass

    @abstractmethod
    def getShapeName(self) -> str:
        pass

    @abstractmethod
    def duplicate(self) -> 'GraphicalObject':
        pass

    @abstractmethod
    def render(self, r: Renderer):
        pass


class AbstractGraphicalObject(GraphicalObject):
    def __init__(self, hot_points: List[Point]):
        self.hot_points = hot_points
        self.hot_point_selected = [False] * len(hot_points)
        self.selected = False
        self.listeners: List[GraphicalObjectListener] = []

    def isSelected(self) -> bool:
        return self.selected

    def setSelected(self, selected: bool):
        if self.selected != selected:
            self.selected = selected
            self._notifySelectionListeners()

    def getNumberOfHotPoints(self) -> int:
        return len(self.hot_points)

    def getHotPoint(self, index: int) -> Point:
        return self.hot_points[index]

    def setHotPoint(self, index: int, point: Point):
        self.hot_points[index] = point
        self._notifyListeners()

    def isHotPointSelected(self, index: int) -> bool:
        return self.hot_point_selected[index]

    def setHotPointSelected(self, index: int, selected: bool):
        self.hot_point_selected[index] = selected
        self._notifyListeners()

    def getHotPointDistance(self, index: int, mouse_point: Point) -> float:
        return GeometryUtil.distanceFromPoint(self.hot_points[index], mouse_point)

    def translate(self, delta: Point):
        self.hot_points = [p.translate(delta) for p in self.hot_points]
        self._notifyListeners()

    def addGraphicalObjectListener(self, l: GraphicalObjectListener):
        self.listeners.append(l)

    def removeGraphicalObjectListener(self, l: GraphicalObjectListener):
        self.listeners.remove(l)

    def _notifyListeners(self):
        for l in self.listeners:
            l.graphicalObjectChanged(self)

    def _notifySelectionListeners(self):
        for l in self.listeners:
            l.graphicalObjectSelectionChanged(self)

    def duplicate(self) -> 'GraphicalObject':
        new = self.__class__(self.hot_points.copy())
        new.hot_point_selected = self.hot_point_selected.copy()
        new.selected = self.selected
        return new


class LineSegment(AbstractGraphicalObject):
    def __init__(self, start: Optional[Point] = None, end: Optional[Point] = None):
        if start is None or end is None:
            super().__init__([Point(-40, 0), Point(40, 0)])
        else:
            super().__init__([start, end])

    def getShapeID(self) -> str:
        return "@LINE"

    def save(self, rows: List[str]):
        p1, p2 = self.hot_points[0], self.hot_points[1]
        rows.append(f"{self.getShapeID()} {p1.x} {p1.y} {p2.x} {p2.y}")

    def load(self, stack: List[GraphicalObject], data: str):
        parts = data.split()
        if len(parts) >= 4:
            x1, y1, x2, y2 = map(int, parts[:4])
            stack.append(LineSegment(Point(x1, y1), Point(x2, y2)))

    def getBoundingBox(self) -> Rectangle:
        xs = [self.hot_points[0].x, self.hot_points[1].x]
        ys = [self.hot_points[0].y, self.hot_points[1].y]
        return Rectangle(min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))

    def selectionDistance(self, mouse_point: Point) -> float:
        return GeometryUtil.distanceFromLineSegment(self.hot_points[0], self.hot_points[1], mouse_point)

    def getShapeName(self) -> str:
        return "Linija"

    def render(self, r: Renderer):
        r.drawLine(self.hot_points[0], self.hot_points[1])

    def duplicate(self) -> 'GraphicalObject':
        return LineSegment(Point(self.hot_points[0].x, self.hot_points[0].y),
                           Point(self.hot_points[1].x, self.hot_points[1].y))


class Oval(AbstractGraphicalObject):
    def __init__(self, top_left: Optional[Point] = None, bottom_right: Optional[Point] = None):
        if top_left is None or bottom_right is None:
            super().__init__([Point(10, 0), Point(0, 10)])
        else:
            super().__init__([top_left, bottom_right])

    def getShapeID(self) -> str:
        return "@OVAL"

    def save(self, rows: List[str]):
        p1, p2 = self.hot_points[0], self.hot_points[1]
        rows.append(f"{self.getShapeID()} {p1.x} {p1.y} {p2.x} {p2.y}")

    def load(self, stack: List[GraphicalObject], data: str):
        parts = data.split()
        if len(parts) >= 4:
            x1, y1, x2, y2 = map(int, parts[:4])
            stack.append(Oval(Point(x1, y1), Point(x2, y2)))

    def getBoundingBox(self) -> Rectangle:
        x0 = min(self.hot_points[0].x, self.hot_points[1].x)
        y0 = min(self.hot_points[0].y, self.hot_points[1].y)
        x1 = max(self.hot_points[0].x, self.hot_points[1].x)
        y1 = max(self.hot_points[0].y, self.hot_points[1].y)
        return Rectangle(x0, y0, x1 - x0, y1 - y0)

    def selectionDistance(self, mouse_point: Point) -> float:
        bbox = self.getBoundingBox()
        if bbox.width <= 0 or bbox.height <= 0:
            return float('inf')
        cx = bbox.x + bbox.width / 2
        cy = bbox.y + bbox.height / 2
        rx = bbox.width / 2
        ry = bbox.height / 2
        dx = (mouse_point.x - cx) / rx if rx != 0 else 0
        dy = (mouse_point.y - cy) / ry if ry != 0 else 0
        return abs(math.hypot(dx, dy) - 1) * min(rx, ry)

    def getShapeName(self) -> str:
        return "Oval"

    def render(self, r: Renderer):
        bbox = self.getBoundingBox()
        if bbox.width <= 0 or bbox.height <= 0:
            return
        cx = bbox.x + bbox.width / 2
        cy = bbox.y + bbox.height / 2
        rx = bbox.width / 2
        ry = bbox.height / 2
        points = []
        steps = 180
        for i in range(steps):
            angle = 2 * math.pi * i / steps
            x = cx + rx * math.cos(angle)
            y = cy + ry * math.sin(angle)
            points.append(Point(int(x), int(y)))
        r.fillPolygon(points)

    def duplicate(self) -> 'GraphicalObject':
        return Oval(Point(self.hot_points[0].x, self.hot_points[0].y),
                    Point(self.hot_points[1].x, self.hot_points[1].y))


class CompositeShape(AbstractGraphicalObject):
    def __init__(self, children: Optional[List[GraphicalObject]] = None):
        super().__init__([])
        self.children = children if children is not None else []

    def getShapeID(self) -> str:
        return "@COMP"

    def save(self, rows: List[str]):
        for child in self.children:
            child.save(rows)
        rows.append(f"{self.getShapeID()} {len(self.children)}")

    def load(self, stack: List[GraphicalObject], data: str):
        try:
            n = int(data)
        except ValueError:
            return
        if len(stack) < n:
            return
        children = [stack.pop() for _ in range(n)]
        children.reverse()
        stack.append(CompositeShape(children))

    def getBoundingBox(self) -> Rectangle:
        if not self.children:
            return Rectangle(0, 0, 0, 0)
        bbox = self.children[0].getBoundingBox()
        min_x, min_y = bbox.x, bbox.y
        max_x, max_y = bbox.x + bbox.width, bbox.y + bbox.height
        for child in self.children[1:]:
            b = child.getBoundingBox()
            min_x = min(min_x, b.x)
            min_y = min(min_y, b.y)
            max_x = max(max_x, b.x + b.width)
            max_y = max(max_y, b.y + b.height)
        return Rectangle(min_x, min_y, max_x - min_x, max_y - min_y)

    def selectionDistance(self, mouse_point: Point) -> float:
        if not self.children:
            return float('inf')
        return min(child.selectionDistance(mouse_point) for child in self.children)

    def getShapeName(self) -> str:
        return "Kompozit"

    def translate(self, delta: Point):
        for child in self.children:
            child.translate(delta)
        self._notifyListeners()

    def render(self, r: Renderer):
        for child in self.children:
            child.render(r)

    def duplicate(self) -> 'GraphicalObject':
        return CompositeShape([child.duplicate() for child in self.children])
