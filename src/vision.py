import cv2
import numpy as np
VEHICLES={2:"Car",3:"Motorcycle",5:"Bus",7:"Truck"}
def estimate_color(roi):
    # Heuristic HSV estimate only; not a trained colour model.
    if roi is None or roi.size==0: return "Unknown"
    b,g,r=[int(v) for v in cv2.resize(roi,(1,1))[0,0]]
    h,s,v=[int(x) for x in cv2.cvtColor(np.uint8([[[b,g,r]]]),cv2.COLOR_BGR2HSV)[0,0]]
    if v<55:return "Black"
    if s<35:return "White" if v>190 else ("Silver/Grey" if v>105 else "Black")
    if h<10 or h>=170:return "Red"
    if h<22:return "Orange"
    if h<35:return "Yellow"
    if h<85:return "Green"
    if h<130:return "Blue"
    if h<160:return "Purple"
    return "Other"
