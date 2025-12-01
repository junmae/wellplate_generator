import os 
# os.chdir("../")
import sys
# sys.path.append('..') # uncomments and adjust if your Boxes.py copy in not in the Python path

import streamlit as st

from boxes import *
from boxes.generators import closedbox


class Example(Boxes):
    """Fully closed box"""

    ui_group = "Box"

    description = """This box is more of a building block than a finished item.
Use a vector graphics program (like Inkscape) to add holes or adjust the base
plate.

See BasedBox for variant with a base."""

    def __init__(self, holes_x: int = 6, holes_y: int = 4, hole_d: float = 5.0, bottom_d: float = 5.0) -> None:
        Boxes.__init__(self)
        self.addSettingsArgs(edges.FingerJointSettings)
        self.buildArgParser("x", "y", "h", "outside")

        self.holes_x = holes_x
        self.holes_y = holes_y
        self.hole_d = hole_d
        self.bottom_d = bottom_d

    def topWithHoles(
        self,
        x,
        y,
        label="Top",
        holes_x=3,          # Number of holes
        holes_y=2,          # Number of holes
        hole_d=10.0,        # Diameter(mm)
        gap_x=20.0,         # Distance between holes(x)
        gap_y=20.0,         # Distance between holes (y)
        margin_x=10.0,      # Distance from left edge to first hole
        margin_y=10.0,      # Distance from bottom edge to first hole
    ):
        
        if holes_x <= 0 or holes_y <= 0:
            return

        # center of first hole and gap between hole
        cx0 = self.spacing/2 + self.thickness + margin_x
        cy0 = self.spacing/2 + self.thickness + margin_y
        step_x = gap_x
        step_y = gap_y

        # (0,0) is Bottom Left
        for iy in range(holes_y):
            cy = cy0 + iy * step_y
            for ix in range(holes_x):
                cx = cx0 + ix * step_x
                self.hole(cx, cy, d=hole_d)

        
    def render(self):
        holes_x = self.holes_x
        holes_y = self.holes_y
        hole_d  = self.hole_d
        bottom_d = self.bottom_d

        x, y, h = self.x, self.y, self.h
        if self.outside:
            x = self.adjustSize(x)
            y = self.adjustSize(y)
            h = self.adjustSize(h)

        t = self.thickness
        d2 = d3 = None

        self.rectangularWall(x=x, y=h, edges="FFFF", move="right", label="Front")
        self.rectangularWall(x=y, y=h, edges="FfFf", move="up", label="Side1")
        self.rectangularWall(x=y, y=h, edges="FfFf", label="Side2")
        self.rectangularWall(x=x, y=h, edges="FFFF", move="left up", label="Back")
        step_x = (x-holes_x*hole_d)/(holes_x+1)
        step_y = (y-holes_y*hole_d)/(holes_y+1)
        
        self.topWithHoles(x=x,y=y,holes_x=holes_x,holes_y=holes_y,hole_d=hole_d, gap_x=step_x+hole_d, gap_y=step_y+hole_d, margin_x=step_x+hole_d/2, margin_y=step_y+hole_d/2)
        self.rectangularWall(x=x, y=y, edges="ffff", move="right", label="Top")
        self.topWithHoles(x=x,y=y,holes_x=holes_x,holes_y=holes_y,hole_d=bottom_d, gap_x=step_x+hole_d, gap_y=step_y+hole_d, margin_x=step_x+hole_d/2, margin_y=step_y+hole_d/2)
        self.rectangularWall(x=x, y=y, edges="ffff", label="Bottom")


    def render_side(self):
        x, y, h = self.x, self.y, self.h

        if self.outside:
            x = self.adjustSize(x)
            y = self.adjustSize(y)
            h = self.adjustSize(h)

        t = self.thickness

        self.rectangularWall(x=x, y=h, edges="FFFF", move="right", label="Front")
        self.rectangularWall(x=y, y=h, edges="FfFf", move="up", label="Side1")
        self.rectangularWall(x=y, y=h, edges="FfFf", label="Side2")
        self.rectangularWall(x=x, y=h, edges="FFFF", move="left up", label="Back")

def change_stroke_color(data):
    svg_text = data.getvalue().decode("utf-8")
    svg_text = svg_text.replace('stroke="rgb(0,0,0)', 'stroke="rgb(255,0,0)')
    svg_text = svg_text.replace('stroke="rgb(0,0,255)', 'stroke="rgb(255,0,0)')
    # svg_bytes_red = svg_text.encode("utf-8")
    return svg_text


x_hole = st.number_input("Number of holes(x)", value=6)
y_hole = st.number_input("Number of holes(y)", value=4)
top_d = st.number_input("Top Diameter(mm)", value=5)
bottom_d = st.number_input("Bottom Diameter(mm)", value=5)
thickness = st.number_input("Plate Thickness(mm)",value=3)
x = st.number_input("Width(mm)", value=156)
y = st.number_input("Depth(mm)", value=96)
h = st.number_input("Height(mm)", value=30)

b = Example(
    holes_x=int(x_hole),
    holes_y=int(y_hole),
    hole_d=float(top_d),    
    bottom_d=float(bottom_d),    
)
b.parseArgs(
    [
        '--reference=0',
        '--debug=0',
        '--outside=true',
        "--spacing=1",
        f'--x={x}',
        f'--y={y}',
        f'--h={h}',
        f'--thickness={thickness}',
        '--format=svg',
        "--FingerJoint_finger=2",
        "--FingerJoint_space=2",
        "--labels=false",
        "--burn=0.1"
    ]
)
b.open()
b.render()
data = b.close()
svg = change_stroke_color(data)

st.image(svg)