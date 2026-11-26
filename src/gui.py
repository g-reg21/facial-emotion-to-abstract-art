import cv2 , os , datetime
from PyQt5 import QtWidgets, QtGui, QtCore
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from mesh import get_landmarks
from train import predict , gather_models
from paint import paint

class MainWindow(QtWidgets.QMainWindow):

    def __init__(self , dims , camera , canvas , image , graph):
        super().__init__()

        self.camera = camera
        self.canvas = canvas
        self.image = image
        self.graph = graph

        self.models = gather_models()

        self.setFocusPolicy(QtCore.Qt.StrongFocus)
        self.setFocus()

        main_widget = QtWidgets.QWidget()
        display = QtWidgets.QWidget()
        detections = QtWidgets.QWidget()

        main_layout = QtWidgets.QHBoxLayout(main_widget)
        main_layout.setContentsMargins(10 , 10 , 10 , 10)
        display_layout = QtWidgets.QVBoxLayout(display)
        display_layout.setContentsMargins(0 , 0 , 0 , 0)  
        detections_layout = QtWidgets.QHBoxLayout(detections)
        detections_layout.setContentsMargins(0 , 0 , 0 , 0)

        detections_layout.addWidget(self.image)
        detections_layout.addWidget(self.graph)
        display_layout.addWidget(self.camera)
        display_layout.addWidget(detections)

        main_layout.addWidget(display)
        main_layout.addWidget(self.canvas)

        self.setFixedSize(dims[0] , dims[1] - 170)
        display.setFixedWidth(dims[0] // 2 - 20)
        self.canvas.setFixedWidth(dims[0] // 2 - 20)

        self.setCentralWidget(main_widget)

    def keyPressEvent(self, event):

        if event.key() == QtCore.Qt.Key_Q:
            QtWidgets.qApp.quit()

        if event.key() == QtCore.Qt.Key_C:

            for text in self.image.figure.texts:
                text.remove()

            if self.camera.landmarks.shape[0] == 478:

                prediction = predict(self.camera.landmarks.reshape(1,-1) , self.models)
                self.image.figure.text(0.5 , 0.8 , prediction.upper() , fontsize=30 , ha='center')

                self.image.show_image(cv2.cvtColor(self.camera.frame, cv2.COLOR_BGR2RGB))
                self.graph.plot(self.camera.landmarks[:,0] , self.camera.landmarks[:,1])

                paint(self.canvas , prediction , 100)

        if event.key() == QtCore.Qt.Key_S:
            
            current_date = datetime.datetime.today()
            painting_path = os.path.join(os.getcwd() , f'paintings/painting_{current_date}.png')

            painting = self.canvas.grab(self.canvas.rect())
            painting.save(painting_path)

        event.accept()

class OpenCVWindow(QtWidgets.QLabel):

    def __init__(self , dims , face_mesh , cam_idx):
        super().__init__()

        self.dims = dims
        self.face_mesh = face_mesh

        self.setWindowFlags(QtCore.Qt.FramelessWindowHint)

        self.cam = cv2.VideoCapture(cam_idx)

        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)

    def update_frame(self):

        success, self.frame = self.cam.read()

        if not success:
            return

        self.image , self.landmarks = get_landmarks(self.face_mesh , self.frame , draw=True)

        resize_fac = (self.dims[0] // 2 , (self.dims[0] // 2) * self.image.shape[0] // self.image.shape[1])
        resized = cv2.resize(self.image, resize_fac, interpolation=cv2.INTER_LINEAR)
        
        height, width, channels = resized.shape
        bytes_per_line = channels * width
        img = QtGui.QImage(resized.data, width, height, bytes_per_line, QtGui.QImage.Format_RGB888)

        self.setPixmap(QtGui.QPixmap.fromImage(img))

class MatplotlibWindow(QtWidgets.QWidget):

    def __init__(self):
        super().__init__()

        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        self.subplot = self.figure.add_subplot(111)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0 , 0 , 0 , 0)
        
        layout.addWidget(self.canvas)

    def plot(self , x , y):

        self.subplot.clear()
        self.subplot.scatter(x , y , color='red' , s=1)
        self.canvas.draw()

    def show_image(self , image):
        
        self.subplot.clear()
        self.subplot.imshow(image)
        self.canvas.draw()
