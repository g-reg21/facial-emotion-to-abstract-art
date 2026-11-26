import random
import numpy as np
from PyQt5 import QtWidgets , QtCore , QtGui

class Canvas(QtWidgets.QWidget):
    
    def __init__(self , frame_width):
        super().__init__()

        self.frame_width = frame_width
        
        self.setAttribute(QtCore.Qt.WA_StyledBackground , True)    
        self.setStyleSheet(f'''
            background-color: rgb(252, 247, 227);
            border: {frame_width}px solid rgb(120, 68, 17);               
        ''')

        self.lines = []
    
    def add_line(self , start_x , start_y , final_x , final_y , color , width):

        self.lines.append((start_x , start_y , final_x , final_y , color , width))
        self.update()

    def paintEvent(self, event):
        
        painter = QtGui.QPainter(self)

        for start_x , start_y , final_x , final_y , color , width in self.lines:

            pen = QtGui.QPen(color , width)
            painter.setPen(pen)
            painter.drawLine(round(start_x) , round(start_y) , round(final_x) , round(final_y))

class Brush():
    
    def __init__(self , canvas):

        self.canvas = canvas

        self.x = 0
        self.y = 0

        self.width = 2
        self.color = QtCore.Qt.black

    @staticmethod
    def quadratic_bezier(t , start_point , end_point , control_point):
        curve_point = (1 - t) ** 2 * start_point + 2 * (1 - t) * t * control_point + t ** 2 * end_point
        return curve_point

    @staticmethod
    def cubic_bezier(t , point_0 , point_1 , point_2 , point_3):
        curve_point = (1 - t) ** 3 * point_0 + 3 * (1 - t) ** 2 * t * point_1 + 3 * (1 - t) * t ** 2 * point_2 + t ** 3 * point_3
        return curve_point

    def draw_segment(self , final_x , final_y):

        self.canvas.add_line(self.x , self.y , final_x , final_y , self.color , self.width)

        self.x = final_x
        self.y = final_y

    def draw_triangle(self , point_1 , point_2):

        self.canvas.add_line(self.x , self.y , point_1[0] , point_1[1] , self.color , self.width)
        self.canvas.add_line(self.x , self.y , point_2[0] , point_2[1] , self.color , self.width)
        self.canvas.add_line(point_1[0] , point_1[1] , point_2[0] , point_2[1] , self.color , self.width)

    def draw_rectangle(self , side_1 , side_2):

        self.canvas.add_line(self.x , self.y , self.x + side_1 , self.y , self.color , self.width)
        self.canvas.add_line(self.x + side_1 , self.y , self.x + side_1 , self.y + side_2 , self.color , self.width)
        self.canvas.add_line(self.x + side_1 , self.y + side_2 , self.x , self.y + side_2 , self.color , self.width)
        self.canvas.add_line(self.x , self.y + side_2 , self.x , self.y , self.color , self.width)
        
    def draw_curve(self, control_point , end_point , steps=100):

        start_point = np.array([self.x , self.y])

        for i in range(steps + 1):

            t = i / steps

            curve_point = self.quadratic_bezier(t , start_point , end_point , control_point)

            if i > 0:
                self.canvas.add_line(prev_point[0] , prev_point[1] , curve_point[0] , curve_point[1] , self.color , self.width)

            prev_point = curve_point

        self.x = end_point[0]
        self.y = end_point[1]

    def draw_circle(self , radius , steps=100):

        k = 0.552284749831

        quarters = []

        quarters.append([
            np.array([self.x , self.y - radius]) ,
            np.array([self.x + k * radius , self.y - radius]) ,
            np.array([self.x + radius , self.y - k * radius]) ,
            np.array([self.x + radius , self.y])
        ])

        quarters.append([
            np.array([self.x + radius , self.y]) ,
            np.array([self.x + radius , self.y + k * radius]) ,
            np.array([self.x + k * radius , self.y + radius]) ,
            np.array([self.x , self.y + radius])
        ])

        quarters.append([
            np.array([self.x , self.y + radius]) ,
            np.array([self.x - k * radius , self.y + radius]) ,
            np.array([self.x - radius , self.y + k * radius]) ,
            np.array([self.x - radius , self.y])
        ])

        quarters.append([
            np.array([self.x - radius , self.y]) ,
            np.array([self.x - radius , self.y - k * radius]) ,
            np.array([self.x - k * radius , self.y - radius]) ,
            np.array([self.x , self.y - radius])
        ])

        for point_0 , point_1 , point_2 , point_3 in quarters:
            for i in range(steps + 1):

                t = i / steps

                curve_point = self.cubic_bezier(t , point_0 , point_1 , point_2 , point_3)

                if i > 0:
                    self.canvas.add_line(prev_point[0], prev_point[1], curve_point[0], curve_point[1], self.color, self.width)

                prev_point = curve_point

def paint(canvas , emotion , scale):
    
    frame_width = canvas.frame_width
    width = canvas.frameGeometry().width()
    height = canvas.frameGeometry().height()

    match emotion:

        case 'angry':
            
            colors = (QtGui.QColor(245, 10, 10) , QtGui.QColor(199, 30, 8) , QtGui.QColor(247, 51, 2))

            brush = Brush(canvas)

            brush.width = random.randint(2 , 5)
            brush.color = random.choice(colors)

            brush.x = random.randint(5 * frame_width , width - 5 * frame_width)
            brush.y = random.randint(5 * frame_width , height - 5 * frame_width)

            max_range_x = min(brush.x - 2 * frame_width , width - brush.x - 2 * frame_width , scale)
            max_range_y = min(brush.y - 2 * frame_width , height - brush.y - 2 * frame_width , scale)

            point_1 = np.array([random.randint(brush.x - max_range_x , brush.x + max_range_x) , 
                                random.randint(brush.y - max_range_y , brush.y + max_range_y)])
            point_2 = np.array([random.randint(brush.x - max_range_x , brush.x + max_range_x) , 
                                random.randint(brush.y - max_range_y , brush.y + max_range_y)])

            brush.draw_triangle(point_1 , point_2)

        case 'disgusted':

            colors = (QtGui.QColor(52, 84, 11) , QtGui.QColor(92, 75, 35) , QtGui.QColor(66, 42, 87))

            brush = Brush(canvas)

            brush.width = random.randint(2 , 5)
            brush.color = random.choice(colors)

            brush.x = random.randint(5 * frame_width , width - 5 * frame_width)
            brush.y = random.randint(5 * frame_width , height - 5 * frame_width)

            line_lenght = random.randint(4 , 8)

            for _ in range(line_lenght):

                max_range_x = min(brush.x - 2 * frame_width , width - brush.x - 2 * frame_width , 2 * scale)
                max_range_y = min(brush.y - 2 * frame_width , height - brush.y - 2 * frame_width , 2 * scale)

                end_point_x = random.randint(brush.x - max_range_x , brush.x + max_range_x)
                end_point_y = random.randint(brush.y - max_range_y , brush.y + max_range_y)

                control_point_x = random.randint(brush.x - max_range_x , brush.x + max_range_x)
                control_point_y = random.randint(brush.y - max_range_y , brush.y + max_range_y)

                end_point = np.array([end_point_x , end_point_y])
                control_point = np.array([control_point_x , control_point_y])

                brush.draw_curve(control_point , end_point)

        case 'fearful':

            colors = (QtGui.QColor(15, 15, 15) , QtGui.QColor(14, 23, 79) , QtGui.QColor(55, 9, 84))

            brush = Brush(canvas)

            brush.width = random.randint(2 , 4)
            brush.color = random.choice(colors)

            brush.x = random.randint(5 * frame_width , width - 5 * frame_width)
            brush.y = random.randint(5 * frame_width , height - 5 * frame_width)

            line_lenght = random.randint(6 , 10)

            for _ in range(line_lenght):

                max_range_x = min(brush.x - 2 * frame_width , width - brush.x - 2 * frame_width , 2 * scale)
                max_range_y = min(brush.y - 2 * frame_width , height - brush.y - 2 * frame_width , 2 * scale)

                end_point_x = random.randint(brush.x - max_range_x , brush.x + max_range_x)
                end_point_y = random.randint(brush.y - max_range_y , brush.y + max_range_y)

                brush.draw_segment(end_point_x , end_point_y)

        case 'happy':

            colors = (QtGui.QColor(245, 233, 15) , QtGui.QColor(237, 141, 57) , QtGui.QColor(110, 228, 235))

            brush = Brush(canvas)

            brush.width = random.randint(2 , 5)
            brush.color = random.choice(colors)

            brush.x = random.randint(5 * frame_width , width - 5 * frame_width)
            brush.y = random.randint(5 * frame_width , height - 5 * frame_width)

            max_range_x = min(brush.x - 2 * frame_width , width - brush.x - 2 * frame_width , scale)
            max_range_y = min(brush.y - 2 * frame_width , height - brush.y - 2 * frame_width , scale)
            max_range = min(max_range_x , max_range_y)

            radius = random.randint(0 , max_range)

            brush.draw_circle(radius)

        case 'neutral':

            colors = (QtGui.QColor(136, 140, 140) , QtGui.QColor(158, 132, 76) , QtGui.QColor(174, 191, 172))

            brush = Brush(canvas)

            brush.width = random.randint(2 , 5)
            brush.color = random.choice(colors)

            brush.x = random.randint(5 * frame_width , width - 5 * frame_width)
            brush.y = random.randint(5 * frame_width , height - 5 * frame_width)

            max_range_x = min(width - brush.x - 2 * frame_width , scale)
            max_range_y = min(height - brush.y - 2 * frame_width , scale)

            side_1 = random.randint(0 , max_range_x)
            side_2 = random.randint(0 , max_range_y)

            brush.draw_rectangle(side_1 , side_2)

        case 'sad':

            colors = (QtGui.QColor(40, 77, 138) , QtGui.QColor(87, 102, 128) , QtGui.QColor(126, 77, 161))

            brush = Brush(canvas)

            brush.width = random.randint(1 , 3)
            brush.color = random.choice(colors)

            num_lines = random.randint(3 , 6)

            for _ in range(num_lines):

                brush.x = random.randint(2 * frame_width , width - 2 * frame_width)
                brush.y = random.randint(2 * frame_width , height // 4 - 2 * frame_width)

                end_point_x = brush.x
                end_point_y = random.randint(height // 2 , height - 2 * frame_width)

                brush.draw_segment(end_point_x , end_point_y)

        case 'surprised':

            colors = (QtGui.QColor(250, 235, 20) , QtGui.QColor(245, 20, 204) , QtGui.QColor(14, 240, 41))

            brush = Brush(canvas)

            brush.width = random.randint(1 , 3)
            brush.color = random.choice(colors)

            brush.x = random.randint(5 * frame_width , width - 5 * frame_width)
            brush.y = random.randint(5 * frame_width , height - 5 * frame_width)

            center_x = brush.x
            center_y = brush.y

            max_range_x = min(brush.x - 2 * frame_width , width - brush.x - 2 * frame_width , 2 * scale)
            max_range_y = min(brush.y - 2 * frame_width , height - brush.y - 2 * frame_width , 2 * scale)

            num_lines = random.randint(10 , 30)

            for _ in range(num_lines):

                end_point_x = random.randint(brush.x - max_range_x , brush.x + max_range_x)
                end_point_y = random.randint(brush.y - max_range_y , brush.y + max_range_y)

                brush.draw_segment(end_point_x , end_point_y)

                brush.x = center_x
                brush.y = center_y

        case _:

            pass
