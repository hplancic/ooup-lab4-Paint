# renderer.py
from abc import ABC, abstractmethod
from typing import List
from geometry import Point


class Renderer(ABC):
    @abstractmethod
    def drawLine(self, s: Point, e: Point):
        pass

    @abstractmethod
    def fillPolygon(self, points: List[Point]):
        pass

    @abstractmethod
    def drawPolygon(self, points: List[Point]):
        pass


class SVGRenderer(Renderer):
    def __init__(self, file_path: str, width: int, height: int):
        self.file_path = file_path
        self.lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">'
        ]

    def drawLine(self, s: Point, e: Point):
        self.lines.append(
            f'<line x1="{s.x}" y1="{s.y}" x2="{e.x}" y2="{e.y}" stroke="black" stroke-width="2"/>'
        )

    def fillPolygon(self, points: List[Point]):
        if len(points) >= 3:
            pts = " ".join(f"{p.x},{p.y}" for p in points)
            self.lines.append(f'<polygon points="{pts}" fill="blue" stroke="red" stroke-width="2"/>')

    def drawPolygon(self, points: List[Point]):
        if len(points) >= 3:
            pts = " ".join(f"{p.x},{p.y}" for p in points)
            self.lines.append(f'<polygon points="{pts}" fill="none" stroke="red" stroke-width="1"/>')

    def close(self):
        self.lines.append("</svg>")
        with open(self.file_path, "w") as f:
            f.write("\n".join(self.lines))
