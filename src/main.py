import sys , tkinter
from PyQt5 import QtWidgets
from gui import MainWindow , OpenCVWindow , MatplotlibWindow
from paint import Canvas
from mesh import init_face_mesh

def main():

    root = tkinter.Tk()
    dims = (root.winfo_screenwidth() , root.winfo_screenheight())
    root.destroy()

    app = QtWidgets.QApplication(sys.argv)
    face_mesh = init_face_mesh(static_image_mode=False)

    camera = OpenCVWindow(dims , face_mesh , cam_idx=1)
    canvas = Canvas(frame_width=15)
    image = MatplotlibWindow()
    graph = MatplotlibWindow()

    main_window = MainWindow(dims , camera , canvas , image , graph)
    main_window.show()

    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
