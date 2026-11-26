# Facial Emotion to Abstract Art

**Turning facial expressions into abstract paintings**

An interactive app, built with Python, that reads your facial expression through the webcam, recognizes one of Ekman's seven basic emotions with a custom Support Vector Machine (no scikit-learn), and paints a matching abstract shape on a canvas, following Wassily Kandinsky's theory of form and color. It is possible to combine different detections, even from different people, to create an abstract piece of art that can be saved in png format and shared!

![App interface](docs/interface.png)

## How it works

1. **Capture**: press `C` and the app grabs the current webcam frame.
2. **Recognition**: [MediaPipe](https://developers.google.com/mediapipe) Face Mesh extracts 478 facial landmarks, and an SVM classifier picks the emotion: anger, disgust, fear, happiness, neutral, sadness or surprise.
3. **Painting**: the emotion is mapped to a Kandinsky-inspired shape, drawn on the canvas at a random position and size.

### Emotions, shapes and colors

| Emotion | Shape | Colors |
|---|---|---|
| Anger | Triangles | Red |
| Happiness | Circles | Yellow, orange, light blue |
| Sadness | Vertical lines | Blue, purple, gray |
| Surprise | Many oblique lines radiating from one point | Yellow, acid green, fuchsia |
| Fear | Broken line | Dark blue, black, purple |
| Disgust | Curved lines with a few sharp points | Olive green, brown |
| Neutral | Squares and rectangles | Gray, beige |

These associations are based on the ideas explained by the Russian painter Wassily Kandinsky in his book *Point and line to plane* (1926), but are just an interpretation of the complex world of human emotions. The link between color, shapes and emotions may be different from person to person, so feel free to tweak the code to better represent you personal taste.
## Requirements

- Python 3.10+
- A webcam
- Tkinter (used to read the screen size; bundled with most Python installs, on some Linux distros install `python3-tk`)

Pinned dependencies (see [`requirements.txt`](requirements.txt)):

| Package | Version | Purpose |
|---|---|---|
| `mediapipe` | 0.10.21 | Facial landmark extraction |
| `PyQt5` | 5.15.11 | GUI |
| `numpy` | 1.26.4 | Data handling |
| `opencv-python` | 4.12.0.88 | Webcam access and image processing |
| `matplotlib` | 3.10.6 | Frame and landmark display |
| `cvxopt` | 1.3.2 | Quadratic programming solver for the SVM |

## Installation

```bash
git clone https://github.com/gabrieleregolini-oss/facial-emotion-to-abstract-art.git
cd facial-emotion-to-abstract-art

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

## Usage

Run all commands from the **repository root**: the scripts look for files and directories using relative paths from the current working directory.

### 1. Prepare the dataset

The model was trained on images from the open-source **RADIATE** (*RAcially DIverse AffecTive Expression*) face stimulus set, created for psychiatric research, using 110 hand-selected examples for each of the 7 emotions.

The images are not included in this repository. Check the dataset's terms of use and obtain it from its official source.
Once you extract the images, place them in `data_set/`, with one subfolder per emotion, split into `train` and `test`:

```
data_set/
├── train/
│   ├── angry/
│   ├── disgusted/
│   ├── fearful/
│   ├── happy/
│   ├── neutral/
│   ├── sad/
│   └── surprised/
└── test/
    └── (same seven subfolders)
```

The folder names must match the ones above exactly: they are used as class labels.

### 2. Train the model

```bash
python src/train.py
```

This extracts the landmarks from every training image, trains one SVM for each pair of emotions and saves the models as `.pkl` files in `models/`. **The app will not start until this step has been run**, since it loads the trained models at startup. `train.py` also contains a testing function that outputs a confusion matrix, useful for assessing the precision of the models.

### 3. Run the app

```bash
python src/main.py
```

### Controls

| Key | Action |
|---|---|
| `C` | Capture a frame, recognize the emotion and paint the matching shape |
| `S` | Save the current canvas as a PNG in `paintings/` |
| `Q` | Quit |

## Configuration

The app was only tested on a MacBook Air, so on other machines a few tweaks may be needed:

- **Camera index**: in `src/main.py` the camera is created with `cam_idx=1`. If the webcam doesn't open or the wrong camera is used, change it to `0`, `2`, etc.
- **Window size**: `MainWindow` in `src/gui.py` sizes the window from your screen resolution (`setFixedSize(...)`). If the layout looks too big or too small, adjust those values.

## Project structure

```
.
├── src/
│   ├── data_set/
│   ├── models/
│   ├── paintings/
│   ├── main.py      
│   ├── gui.py       
│   ├── paint.py     
│   ├── mesh.py      
│   └── train.py           
├── requirements.txt
```

| Module | Contents |
|---|---|
| `main` | Creates the window, camera, canvas and plots; running it starts the app |
| `gui` | `MainWindow` (container and key handling), `OpenCVWindow` (live webcam feed), `MatplotlibWindow` (captured frame and landmark plot) |
| `paint` | `Canvas` (painting surface) and the objects and functions used to draw the shapes |
| `mesh` | MediaPipe Face Mesh initialization and landmark normalization |
| `train` | Data preparation, SVM training, one-vs-one prediction and testing |

## The classifier

The SVM is implemented from scratch, using CVXOPT only to solve the quadratic program of the dual problem:

- **Kernel**: Gaussian RBF, `K(x, x') = exp(-γ‖x − x'‖²)`, with `γ = 0.5`
- **Soft margin**: `C = 1.0`
- **Multi-class**: one-vs-one. 21 binary classifiers are trained (one per pair of emotions) and the emotion with the most votes wins
- **Features**: each face is a 956-dimensional vector (478 landmarks × x, y). Landmarks are normalized before use: centered on the midpoint between the eyes and scaled by the face's bounding range.

## Results

Accuracy is measured on the test set as the fraction of examples classified correctly:

| Emotion | Accuracy |
|---|---|
| Neutral | 0.90 |
| Surprise | 0.85 |
| Anger | 0.65 |
| Happiness | 0.60 |
| Disgust | 0.50 |
| Fear | 0.35 |
| Sadness | 0.30 |

The model does well on surprise, neutral, anger and happiness, but struggles with fear and sadness, which are often confused with other emotions. The average over the seven classes is about 0.59. A further optimization of the parameters or a broader selection of training data may improve the classifier's precision.

## Documentation

The full write-up (in Italian) is in [`docs/`](docs/): *La forma delle emozioni – Trasformare le espressioni umane in un'opera d'arte*. It contains an analysis of Kandinskij's theory, the app architecture, the SVM mathematics and an analysis of the results.

## References

- Wassily Kandinsky, *Concerning the Spiritual in Art*, 1911
- Wassily Kandinsky, *Point and Line to Plane*, 1926
- Paul Ekman and Wallace V. Friesen, "Constants across cultures in the face and emotion", *Journal of Personality and Social Psychology*, 17(2), 124–129, 1971
- Conley, M. I., Dellarco, D. V., Rubien-Thomas, E., Cohen, A. O., Cervera, A., Tottenham, N., & Casey, B. J. (2018). The racially diverse affective expression (RADIATE) face stimulus set. *Psychiatry Research*.
- Tottenham, N., Tanaka, J. W., Leon, A. C., McCarry, T., Nurse, M., Hare, T. A., Marcus, D. J., Westerlund, A., Casey, B. J., & Nelson, C. (2009). The NimStim set of facial expressions: Judgments from untrained research participants. *Psychiatry Research*, 168(3), 242–249.

## License

Released under the [MIT License](LICENSE).
