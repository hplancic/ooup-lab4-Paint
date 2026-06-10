# document_model.py
from abc import ABC, abstractmethod
from typing import List, Optional
from geometry import Point
from graphical_object import GraphicalObject, GraphicalObjectListener


class DocumentModelListener(ABC):
    @abstractmethod
    def documentChange(self):
        pass


class DocumentModel:
    SELECTION_PROXIMITY = 10.0

    def __init__(self):
        self.objects: List[GraphicalObject] = []
        self.selected_objects: List[GraphicalObject] = []
        self.listeners: List[DocumentModelListener] = []
        self.go_listener = self._createGoListener()

    def _createGoListener(self) -> GraphicalObjectListener:
        class Listener(GraphicalObjectListener):
            def __init__(self, outer):
                self.outer = outer

            def graphicalObjectChanged(self, go: GraphicalObject):
                self.outer.notifyListeners()

            def graphicalObjectSelectionChanged(self, go: GraphicalObject):
                if go.isSelected():
                    if go not in self.outer.selected_objects:
                        self.outer.selected_objects.append(go)
                else:
                    if go in self.outer.selected_objects:
                        self.outer.selected_objects.remove(go)
                self.outer.notifyListeners()

        return Listener(self)

    def clear(self):
        for obj in self.objects:
            obj.removeGraphicalObjectListener(self.go_listener)
        self.objects.clear()
        self.selected_objects.clear()
        self.notifyListeners()

    def addGraphicalObject(self, obj: GraphicalObject):
        self.objects.append(obj)
        obj.addGraphicalObjectListener(self.go_listener)
        self.notifyListeners()

    def removeGraphicalObject(self, obj: GraphicalObject):
        if obj in self.objects:
            self.objects.remove(obj)
            obj.removeGraphicalObjectListener(self.go_listener)
            if obj in self.selected_objects:
                self.selected_objects.remove(obj)
            self.notifyListeners()

    def list(self) -> List[GraphicalObject]:
        return self.objects.copy()

    def addDocumentModelListener(self, l: DocumentModelListener):
        self.listeners.append(l)

    def removeDocumentModelListener(self, l: DocumentModelListener):
        self.listeners.remove(l)

    def notifyListeners(self):
        for l in self.listeners:
            l.documentChange()

    def getSelectedObjects(self) -> List[GraphicalObject]:
        return self.selected_objects.copy()

    def increaseZ(self, go: GraphicalObject):
        idx = self.objects.index(go)
        if idx < len(self.objects) - 1:
            self.objects[idx], self.objects[idx + 1] = self.objects[idx + 1], self.objects[idx]
            self.notifyListeners()

    def decreaseZ(self, go: GraphicalObject):
        idx = self.objects.index(go)
        if idx > 0:
            self.objects[idx], self.objects[idx - 1] = self.objects[idx - 1], self.objects[idx]
            self.notifyListeners()

    def findSelectedGraphicalObject(self, mouse_point: Point) -> Optional[GraphicalObject]:
        closest = None
        min_dist = float('inf')
        for obj in reversed(self.objects):
            d = obj.selectionDistance(mouse_point)
            if d < self.SELECTION_PROXIMITY and d < min_dist:
                min_dist = d
                closest = obj
        return closest

    def findSelectedHotPoint(self, obj: GraphicalObject, mouse_point: Point) -> int:
        min_dist = float('inf')
        idx = -1
        for i in range(obj.getNumberOfHotPoints()):
            d = obj.getHotPointDistance(i, mouse_point)
            if d < self.SELECTION_PROXIMITY and d < min_dist:
                min_dist = d
                idx = i
        return idx
