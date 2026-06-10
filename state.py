# state.py - final corrected version
from abc import ABC, abstractmethod
from geometry import Point, GeometryUtil
from document_model import DocumentModel
from graphical_object import GraphicalObject, CompositeShape
from renderer import Renderer
from typing import List, Optional, Tuple


class State(ABC):
    @abstractmethod
    def mouseDown(self, mouse_point: Point, shift_down: bool, ctrl_down: bool):
        pass

    @abstractmethod
    def mouseUp(self, mouse_point: Point, shift_down: bool, ctrl_down: bool):
        pass

    @abstractmethod
    def mouseDragged(self, mouse_point: Point):
        pass

    @abstractmethod
    def keyPressed(self, key_code: int):
        pass

    @abstractmethod
    def afterDraw(self, r: Renderer, go: GraphicalObject):
        pass

    @abstractmethod
    def afterDrawAll(self, r: Renderer):
        pass

    @abstractmethod
    def onLeaving(self):
        pass


class IdleState(State):
    def mouseDown(self, mouse_point: Point, shift_down: bool, ctrl_down: bool):
        pass

    def mouseUp(self, mouse_point: Point, shift_down: bool, ctrl_down: bool):
        pass

    def mouseDragged(self, mouse_point: Point):
        pass

    def keyPressed(self, key_code: int):
        pass

    def afterDraw(self, r: Renderer, go: GraphicalObject):
        pass

    def afterDrawAll(self, r: Renderer):
        pass

    def onLeaving(self):
        pass


class AddShapeState(State):
    def __init__(self, model: DocumentModel, prototype: GraphicalObject):
        self.model = model
        self.prototype = prototype
        self.firstClickPoint: Optional[Point] = None

    def mouseDown(self, mouse_point: Point, shift_down: bool, ctrl_down: bool):
        self.firstClickPoint = mouse_point
        obj = self.prototype.duplicate()
        bbox = obj.getBoundingBox()
        cx = bbox.x + bbox.width / 2
        cy = bbox.y + bbox.height / 2
        dx = mouse_point.x - cx
        dy = mouse_point.y - cy
        obj.translate(Point(int(dx), int(dy)))
        self.model.addGraphicalObject(obj)

    def mouseUp(self, mouse_point: Point, shift_down: bool, ctrl_down: bool):
        self.firstClickPoint = None

    def mouseDragged(self, mouse_point: Point):
        pass

    def keyPressed(self, key_code: int):
        pass

    def afterDraw(self, r: Renderer, go: GraphicalObject):
        pass

    def afterDrawAll(self, r: Renderer):
        pass

    def onLeaving(self):
        pass


class SelectShapeState(State):
    def __init__(self, model: DocumentModel):
        self.model = model
        self.hotDragData: Optional[Tuple[GraphicalObject, int, Point, Point]] = None
        self.objectDragData: Optional[Tuple[List[GraphicalObject], Point]] = None
    
    def mouseDown(self, mouse_point: Point, shift_down: bool, ctrl_down: bool):
        # First, check if we have a single selected object and the click is on one of its hot points
        selected = self.model.getSelectedObjects()
        if len(selected) == 1:
            obj = selected[0]
            hp_idx = self.model.findSelectedHotPoint(obj, mouse_point)
            if hp_idx != -1:
                # Start hot‑point drag
                original_hot = obj.getHotPoint(hp_idx)
                self.hotDragData = (obj, hp_idx, original_hot, mouse_point)
                self.objectDragData = None
                return

        # No hot point on a single selected object – proceed with normal selection
        obj = self.model.findSelectedGraphicalObject(mouse_point)
        if obj is not None:
            # If we already have a single selected object and this is the same object,
            # we already handled hot points above, so here we just toggle selection.
            # But we still need to handle dragging of the whole object.
            if not ctrl_down:
                for o in selected:
                    o.setSelected(False)
            obj.setSelected(not obj.isSelected())
            if obj.isSelected():
                self.objectDragData = (self.model.getSelectedObjects().copy(), mouse_point)
            else:
                self.objectDragData = None
            self.hotDragData = None
        else:
            # Click on empty space – clear selection
            if not ctrl_down:
                for o in selected:
                    o.setSelected(False)
            self.objectDragData = None
            self.hotDragData = None

    def mouseUp(self, mouse_point: Point, shift_down: bool, ctrl_down: bool):
        self.hotDragData = None
        self.objectDragData = None

    def mouseDragged(self, mouse_point: Point):
        if self.hotDragData is not None:
            obj, hp_idx, original_hot, original_mouse = self.hotDragData
            dx = mouse_point.x - original_mouse.x
            dy = mouse_point.y - original_mouse.y
            new_hot = Point(original_hot.x + dx, original_hot.y + dy)
            obj.setHotPoint(hp_idx, new_hot)
            self.model.notifyListeners()
        elif self.objectDragData is not None:
            dragged_objs, original_mouse = self.objectDragData
            dx = mouse_point.x - original_mouse.x
            dy = mouse_point.y - original_mouse.y
            for go in dragged_objs:
                go.translate(Point(dx, dy))
            self.objectDragData = (dragged_objs, mouse_point)
            self.model.notifyListeners()

    def keyPressed(self, key_code: int):
        for obj in self.model.getSelectedObjects():
            if key_code == 38:
                obj.translate(Point(0, -1))
            elif key_code == 40:
                obj.translate(Point(0, 1))
            elif key_code == 37:
                obj.translate(Point(-1, 0))
            elif key_code == 39:
                obj.translate(Point(1, 0))
            elif key_code == 107:
                self.model.increaseZ(obj)
            elif key_code == 109:
                self.model.decreaseZ(obj)
        if key_code == 71:
            sel = self.model.getSelectedObjects()
            if len(sel) > 1:
                comp = CompositeShape(sel.copy())
                for o in sel:
                    self.model.removeGraphicalObject(o)
                self.model.addGraphicalObject(comp)
                comp.setSelected(True)
        elif key_code == 85:
            sel = self.model.getSelectedObjects()
            if len(sel) == 1 and isinstance(sel[0], CompositeShape):
                comp = sel[0]
                children = comp.children.copy()
                comp.setSelected(False)
                self.model.removeGraphicalObject(comp)
                for ch in children:
                    self.model.addGraphicalObject(ch)
                    ch.setSelected(True)

    def afterDraw(self, r: Renderer, go: GraphicalObject):
        if not go.isSelected():
            return
        bbox = go.getBoundingBox()
        corners = [
            Point(bbox.x, bbox.y),
            Point(bbox.x + bbox.width, bbox.y),
            Point(bbox.x + bbox.width, bbox.y + bbox.height),
            Point(bbox.x, bbox.y + bbox.height)
        ]
        r.drawPolygon(corners)
        if len(self.model.getSelectedObjects()) == 1 and go in self.model.getSelectedObjects():
            for i in range(go.getNumberOfHotPoints()):
                hp = go.getHotPoint(i)
                sq = [
                    Point(hp.x - 3, hp.y - 3),
                    Point(hp.x + 3, hp.y - 3),
                    Point(hp.x + 3, hp.y + 3),
                    Point(hp.x - 3, hp.y + 3)
                ]
                r.drawPolygon(sq)

    def afterDrawAll(self, r: Renderer):
        pass

    def onLeaving(self):
        for obj in self.model.getSelectedObjects():
            obj.setSelected(False)


class EraserState(State):
    def __init__(self, model: DocumentModel):
        self.model = model
        self.points: List[Point] = []

    def mouseDown(self, mouse_point: Point, shift_down: bool, ctrl_down: bool):
        self.points = [mouse_point]

    def mouseUp(self, mouse_point: Point, shift_down: bool, ctrl_down: bool):
        if len(self.points) < 2:
            self.points = []
            return
        to_remove = []
        for obj in self.model.list():
            bbox = obj.getBoundingBox()
            for i in range(len(self.points) - 1):
                a1, a2 = self.points[i], self.points[i+1]
                edges = [
                    (Point(bbox.x, bbox.y), Point(bbox.x + bbox.width, bbox.y)),
                    (Point(bbox.x + bbox.width, bbox.y), Point(bbox.x + bbox.width, bbox.y + bbox.height)),
                    (Point(bbox.x + bbox.width, bbox.y + bbox.height), Point(bbox.x, bbox.y + bbox.height)),
                    (Point(bbox.x, bbox.y + bbox.height), Point(bbox.x, bbox.y))
                ]
                for e1, e2 in edges:
                    if GeometryUtil.lineSegmentsIntersect(a1, a2, e1, e2):
                        to_remove.append(obj)
                        break
                else:
                    if bbox.contains(a1) or bbox.contains(a2):
                        to_remove.append(obj)
                        break
        for obj in to_remove:
            self.model.removeGraphicalObject(obj)
        self.points = []

    def mouseDragged(self, mouse_point: Point):
        if self.points:
            self.points.append(mouse_point)

    def keyPressed(self, key_code: int):
        pass

    def afterDraw(self, r: Renderer, go: GraphicalObject):
        pass

    def afterDrawAll(self, r: Renderer):
        for i in range(len(self.points) - 1):
            r.drawLine(self.points[i], self.points[i+1])

    def onLeaving(self):
        self.points = []