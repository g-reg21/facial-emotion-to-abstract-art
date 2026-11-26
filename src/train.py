import os , cv2 , pickle , itertools
import numpy as np
from cvxopt import matrix , solvers
from mesh import init_face_mesh , get_landmarks

def prepare_data(set):

    data_dir = os.path.join(os.getcwd() , f'data_set/{set}')

    outputX , outputY = [] , []
    face_mesh = init_face_mesh()

    for emotion in os.listdir(data_dir):
        if emotion.startswith('.'): continue

        for image in os.listdir(os.path.join(data_dir , emotion)):
            if image.startswith('.'): continue

            image_path = os.path.join(os.path.join(data_dir , emotion) , image)
            image = cv2.imread(image_path)
            _ , landmarks = get_landmarks(face_mesh , image)

            if landmarks.shape[0] == 478:
                outputX.append(landmarks.flatten())
                outputY.append(emotion)

    X , Y = np.array(outputX) , np.array(outputY)

    with open(os.path.join(os.getcwd() , f'data_set/{set}_data.pkl') , 'wb') as file:
        pickle.dump((X , Y) , file)

def split_data(X , Y , em1 , em2):

    em1_idx = np.where(Y == f'{em1}')[0]
    em2_idx = np.where(Y == f'{em2}')[0]
    idx = np.concatenate((em1_idx , em2_idx))

    X = X[idx]
    Y = np.array([1 if e == f'{em1}' else -1 for e in Y if e in (f'{em1}' , f'{em2}')])
    
    return X , Y

def kernel(X1, X2=None , gamma=0.5):

    if X2 is None:
        X2 = X1

    sq1 = np.sum(X1**2, axis=1)[: , None]
    sq2 = np.sum(X2**2, axis=1)[None , :]
    
    return np.exp(-gamma * (sq1 + sq2 - 2 * X1 @ X2.T))

def train_model(X , y , C=1.0 , gamma=0.5):

    n = X.shape[0]
    K = kernel(X , gamma=gamma)
    Y = np.diag(y)

    P = matrix(Y @ K @ Y , tc='d')
    q = matrix(-np.ones(n))
    G = matrix(np.vstack((-np.eye(n) , np.eye(n))))
    h = matrix(np.hstack((np.zeros(n) , np.ones(n) * C)))
    A = matrix(y , (1 , n) , tc='d')
    b = matrix(0.0)

    sol = solvers.qp(P , q , G , h , A , b)
    alpha = np.ravel(sol['x'])

    sv = alpha > 1e-5
    sv_X , sv_y , sv_alpha = X[sv] , y[sv] , alpha[sv]

    b = np.mean(sv_y - np.sum(sv_alpha * sv_y * kernel(sv_X , gamma=gamma) , axis=1))

    model = {
        'sv_X' : sv_X ,
        'sv_y' : sv_y ,
        'sv_alpha' : sv_alpha ,
        'b' : b ,
        'gamma' : gamma
    }

    return model

def gather_models():

    models = []

    emotions = [e for e in os.listdir(os.path.join(os.getcwd(), 'data_set/train')) if not e.startswith('.')]
    pairs = [pair for pair in itertools.combinations(emotions, 2)]

    for pair in pairs:

        with open(os.path.join(os.getcwd() , f'models/model_{pair[0]}-{pair[1]}.pkl') , 'rb') as file:
            model = pickle.load(file)

        models.append((model , pair[0] , pair[1]))

    return models

def predict(x , models):

    preds = []

    for model in models:

        sv_X = model[0]['sv_X'] 
        sv_y = model[0]['sv_y']
        sv_alpha = model[0]['sv_alpha']
        b = model[0]['b']
        gamma = model[0]['gamma']

        K = kernel(x , sv_X , gamma=gamma)
        pred = np.sign(np.sum(sv_alpha * sv_y * K) + b)

        match pred:
            case 1.0: preds.append(model[1])
            case -1.0: preds.append(model[2])

    final_decision = max(set(preds) , key=preds.count)

    return final_decision

def test_model():
    
    map = {'angry':0,'disgusted':1,'fearful':2,'happy':3,'neutral':4,'sad':5,'surprised':6}
    c_matrix = [[0 for _ in range(7)] for _ in range(7)]
    
    prepare_data('test')

    with open(os.path.join(os.getcwd() , 'data_set/test_data.pkl') , 'rb') as file:
        data = pickle.load(file)

    X , Y = data[0] , data[1]

    models = gather_models()

    for example , label in zip(X , Y):
        pred = predict(example.reshape(1,-1) , models)
        c_matrix[map[f'{label}']][map[f'{pred}']] += 1

    c_matrix = [[round(e / sum(r) , 2) for e in r] for r in c_matrix]
    
    return np.array(c_matrix)

def main():

    prepare_data('train')

    with open(os.path.join(os.getcwd() , 'data_set/train_data.pkl') , 'rb') as file:
        data = pickle.load(file)

    X_raw , Y_raw = data[0] , data[1]

    emotions = [e for e in os.listdir(os.path.join(os.getcwd(), 'data_set/train')) if not e.startswith('.')]
    pairs = [pair for pair in itertools.combinations(emotions, 2)]

    for pair in pairs:

        X , Y = split_data(X_raw , Y_raw , pair[0] , pair[1])
        model = train_model(X , Y , 1.0 , 0.5)

        with open(os.path.join(os.getcwd() , f'models/model_{pair[0]}-{pair[1]}.pkl') , 'wb') as file:
            pickle.dump(model , file)

    c_matrix = test_model()
    print(c_matrix)

if __name__ == '__main__':
    main()
