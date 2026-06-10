# gui.py – fully corrected with documentChange and dotted‑line fallback
import tkinter as tk
from tkinter import filedialog, messagebox
from geometry import Point
from state import State, IdleState, AddShapeState, SelectShapeState, EraserState
from document_model import DocumentModel, DocumentModelListener
from graphical_object import GraphicalObject, LineSegment, Oval, CompositeShape
from renderer import Renderer, SVGRenderer
from typing import List
import math


class G2DRenderer(Renderer):
    def __init__(self, canvas):
        self.canvas = canvas

    def drawLine(self, s: Point, e: Point):
        # Workaround for Tkinter's inability to draw diagonal lines on some systems
        # Draw a sequence of small filled circles (dots) along the line
        steps = max(abs(e.x - s.x), abs(e.y - s.y))
        if steps == 0:
            return
        dot_radius = 2
        for i in range(steps + 1):
            t = i / steps
            x = int(s.x + t * (e.x - s.x))
            y = int(s.y + t * (e.y - s.y))
            self.canvas.create_oval(x - dot_radius, y - dot_radius,
                                    x + dot_radius, y + dot_radius,
                                    fill="black", outline="")

    def drawPolygon(self, points):
        if len(points) < 3:
            return
        coords = []
        for p in points:
            coords.extend([p.x, p.y])
        self.canvas.create_polygon(coords, fill="", outline="red", width=1)

    def fillPolygon(self, points):
        if len(points) < 3:
            return
        coords = []
        for p in points:
            coords.extend([p.x, p.y])
        self.canvas.create_polygon(coords, fill="blue", outline="red", width=2)


class Canvas(tk.Canvas, DocumentModelListener):
    def __init__(self, master, model: DocumentModel, **kwargs):
        super().__init__(master, **kwargs)
        self.model = model
        self.model.addDocumentModelListener(self)
        self.state: State = IdleState()
        self.bind("<Button-1>", self.onMouseDown)
        self.bind("<B1-Motion>", self.onMouseDragged)
        self.bind("<ButtonRelease-1>", self.onMouseUp)
        self.bind("<Key>", self.onKeyPressed)
        self.bind("<Motion>", self.onMouseMotion)
        self.focus_set()

    # REQUIRED BY DocumentModelListener
    def documentChange(self):
        self.refresh()

    def refresh(self):
        self.delete("all")
        renderer = G2DRenderer(self)
        for go in self.model.list():
            go.render(renderer)
            self.state.afterDraw(renderer, go)
        self.state.afterDrawAll(renderer)
        self.update_idletasks()

    def setState(self, state: State):
        self.state.onLeaving()
        self.state = state

    def onMouseDown(self, event):
        self.state.mouseDown(Point(event.x, event.y),
                             bool(event.state & 0x0001),
                             bool(event.state & 0x0004))
        self.refresh()

    def onMouseUp(self, event):
        self.state.mouseUp(Point(event.x, event.y),
                           bool(event.state & 0x0001),
                           bool(event.state & 0x0004))
        self.refresh()

    def onMouseDragged(self, event):
        self.state.mouseDragged(Point(event.x, event.y))
        self.refresh()

    def onKeyPressed(self, event):
        if event.keycode == 27:  # ESC
            self.setState(IdleState())
        else:
            self.state.keyPressed(event.keycode)
        self.refresh()

    def onMouseMotion(self, event):
        if isinstance(self.state, AddShapeState) and self.state.firstClickPoint is not None:
            self.state.mouseDragged(Point(event.x, event.y))
            self.refresh()


class Toolbar(tk.Frame):
    def __init__(self, master, canvas: Canvas, model: DocumentModel, **kwargs):
        super().__init__(master, **kwargs)
        self.canvas = canvas
        self.model = model

        tools = [
            ("Pohrani", self.saveDrawing),
            ("Učitaj", self.loadDrawing),
            ("Dodaj liniju", lambda: canvas.setState(AddShapeState(model, LineSegment()))),
            ("Dodaj oval", lambda: canvas.setState(AddShapeState(model, Oval()))),
            ("Selektiraj", lambda: canvas.setState(SelectShapeState(model))),
            ("Gumica", lambda: canvas.setState(EraserState(model))),
            ("SVG Export", self.exportSVG)
        ]

        for text, cmd in tools:
            btn = tk.Button(self, text=text, command=cmd)
            btn.pack(side=tk.LEFT, padx=5, pady=5)

    def saveDrawing(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt",
                                            filetypes=[("Text files", "*.txt")])
        if not path:
            return
        rows = []
        for obj in self.model.list():
            obj.save(rows)
        try:
            with open(path, 'w') as f:
                f.write("\n".join(rows))
            messagebox.showinfo("Info", f"Crtež pohranjen u {path}")
        except Exception as e:
            messagebox.showerror("Error", f"Greška pri pohrani: {str(e)}")

    def loadDrawing(self):
        path = filedialog.askopenfilename(filetypes=[("Text files", "*.txt")])
        if not path:
            return
        try:
            with open(path, 'r') as f:
                lines = f.read().splitlines()
        except Exception as e:
            messagebox.showerror("Error", f"Greška pri čitanju: {str(e)}")
            return
        stack = []
        prototypes = {
            "@LINE": LineSegment(),
            "@OVAL": Oval(),
            "@COMP": CompositeShape()
        }
        for line in lines:
            if not line.strip():
                continue
            parts = line.split(maxsplit=1)
            sid = parts[0]
            data = parts[1] if len(parts) > 1 else ""
            if sid in prototypes:
                prototypes[sid].load(stack, data)
        self.model.clear()
        for obj in stack:
            self.model.addGraphicalObject(obj)

    def exportSVG(self):
        path = filedialog.asksaveasfilename(defaultextension=".svg",
                                            filetypes=[("SVG files", "*.svg")])
        if not path:
            return
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        renderer = SVGRenderer(path, w, h)
        for go in self.model.list():
            go.render(renderer)
            if go.isSelected():
                bbox = go.getBoundingBox()
                corners = [
                    Point(bbox.x, bbox.y),
                    Point(bbox.x + bbox.width, bbox.y),
                    Point(bbox.x + bbox.width, bbox.y + bbox.height),
                    Point(bbox.x, bbox.y + bbox.height)
                ]
                for i in range(4):
                    renderer.drawLine(corners[i], corners[(i + 1) % 4])
        renderer.close()
        messagebox.showinfo("Info", f"Crtež eksportiran u {path}")


class VectorEditor(tk.Tk):
    def __init__(self, initial_objects: List[GraphicalObject] = None):
        super().__init__()
        self.title("Paint")
        self.geometry("800x600")
        self.model = DocumentModel()
        if initial_objects:
            for obj in initial_objects:
                self.model.addGraphicalObject(obj)
        self.canvas = Canvas(self, self.model, bg="white")
        self.canvas.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True)
        self.toolbar = Toolbar(self, self.canvas, self.model)
        self.toolbar.pack(side=tk.TOP, fill=tk.X)