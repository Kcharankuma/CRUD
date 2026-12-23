# 1. Handwritten Digit Recognition – MNIST
import tensorflow as tf
import matplotlib.pyplot as plt
import numpy as np

(x,y),(xt,yt) = tf.keras.datasets.mnist.load_data()
x,xt = x/255.0,xt/255.0

model = tf.keras.Sequential([
    tf.keras.layers.Flatten(input_shape=(28,28)),
    tf.keras.layers.Dense(128,activation='relu'),
    tf.keras.layers.Dense(10,activation='softmax')
])

model.compile(optimizer='adam',
    loss='sparse_categorical_crossentropy',
    metrics=['accuracy'])

model.fit(x,y,epochs=10,validation_split=0.1)
print("Test Accuracy:",model.evaluate(xt,yt)[1])

p = np.argmax(model.predict(xt[:10]),axis=1)
plt.figure(figsize=(10,4))
for i in range(10):
    plt.subplot(2,5,i+1)
    plt.imshow(xt[i],cmap='gray')
    plt.title(f"Actual: {yt[i]}\nPredicted: {p[i]}")
    plt.axis('off')
plt.tight_layout()
plt.show()
================================================================================
2. Comparison of Activation Functions

import tensorflow as tf
import matplotlib.pyplot as plt

(x,y),(xt,yt) = tf.keras.datasets.mnist.load_data()
x,xt = x/255.0,xt/255.0
names = ['relu','sigmoid','tanh']
h,acc = {},[]

for a in names:
    m = tf.keras.Sequential([
        tf.keras.layers.Flatten(input_shape=(28,28)),
        tf.keras.layers.Dense(128,activation=a),
        tf.keras.layers.Dense(64,activation=a),
        tf.keras.layers.Dense(10,activation='softmax')])
    m.compile(optimizer='adam',
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy'])
    h[a] = m.fit(x,y,epochs=10,validation_split=0.1,
                 verbose=0).history
    acc.append(m.evaluate(xt,yt,verbose=0)[1])
    print(a,"Test Accuracy:",acc[-1])

plt.bar(names,acc)
plt.ylim(0.9,1)
plt.title("Activation Function Comparison")
plt.show()

for metric in ['accuracy','val_accuracy','val_loss']:
    plt.figure()
    for a in names:
        plt.plot(h[a][metric],label=a)
    plt.title(metric)
    plt.xlabel("Epoch")
    plt.legend()
    plt.show()
===========================================================
3. CNN Image Classification – CIFAR-10
import tensorflow as tf
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix,classification_report

(x,y),(xt,yt) = tf.keras.datasets.cifar10.load_data()
names = ['airplane','automobile','bird','cat','deer',
         'dog','frog','horse','ship','truck']
x,xt = x/255.0,xt/255.0

L = tf.keras.layers
model = tf.keras.Sequential([
    L.Conv2D(32,3,activation='relu',input_shape=(32,32,3)),
    L.MaxPooling2D(),
    L.Conv2D(64,3,activation='relu'),
    L.MaxPooling2D(),
    L.Conv2D(64,3,activation='relu'),
    L.Flatten(),L.Dense(64,activation='relu'),
    L.Dense(10,activation='softmax')])

model.compile(optimizer='adam',
    loss='sparse_categorical_crossentropy',
    metrics=['accuracy'])
h = model.fit(x,y,epochs=10,batch_size=64,
              validation_split=0.1)
print("Test Loss, Accuracy:",model.evaluate(xt,yt))

p = np.argmax(model.predict(xt),axis=1)
print(classification_report(yt.flatten(),p,target_names=names))
sns.heatmap(confusion_matrix(yt.flatten(),p),
            annot=True,fmt='d',xticklabels=names,
            yticklabels=names,cmap='Blues')
plt.show()

for i in range(12):
    plt.subplot(3,4,i+1)
    plt.imshow(xt[i])
    plt.title(f"Actual: {names[yt[i,0]]}\nPredicted: {names[p[i]]}")
    plt.axis('off')
plt.tight_layout()
plt.show()

================================================================================
4. U-Net Image Segmentation
import tensorflow as tf
import tensorflow_datasets as tfds
import matplotlib.pyplot as plt
import numpy as np

ds = tfds.load('oxford_iiit_pet')
def prep(s):
    x = tf.image.resize(s['image'],(128,128))/255
    y = tf.image.resize(s['segmentation_mask'],
                        (128,128),method='nearest')
    return x,tf.cast(y,tf.int32)-1

train = ds['train'].map(prep).batch(16)
test = ds['test'].map(prep).batch(16)

L = tf.keras.layers
def conv(x,n):
    x = L.Conv2D(n,3,activation='relu',padding='same')(x)
    return L.Conv2D(n,3,activation='relu',padding='same')(x)

i = L.Input((128,128,3))
c1 = conv(i,32)
c2 = conv(L.MaxPooling2D()(c1),64)
b = conv(L.MaxPooling2D()(c2),128)
d = conv(L.Concatenate()([L.UpSampling2D()(b),c2]),64)
d = conv(L.Concatenate()([L.UpSampling2D()(d),c1]),32)
o = L.Conv2D(3,1,activation='softmax')(d)
model = tf.keras.Model(i,o)

model.compile(optimizer='adam',
    loss='sparse_categorical_crossentropy',
    metrics=['accuracy'])
model.fit(train,validation_data=test,epochs=5)

x,y = next(iter(test))
p = np.argmax(model.predict(x),axis=-1)
for j in range(3):
    for k,img in enumerate([x[j],y[j,:,:,0],p[j]]):
        plt.subplot(3,3,j*3+k+1)
        plt.imshow(img,cmap='gray')
        plt.title(['Original Image','Actual Mask',
                   'Predicted Mask'][k])
        plt.axis('off')
plt.tight_layout()
plt.show()
===============================================================
5. Image Caption Generation – CNN and LSTM

import tensorflow as tf
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import kagglehub, os
from tensorflow.keras import layers as L
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.utils import pad_sequences

path = kagglehub.dataset_download(
    "aladdinpersson/flickr8kimagescaptions")
df = pd.read_csv(os.path.join(path,"captions.txt")).dropna()
df = df.iloc[:1000]
texts = ["startseq "+s.lower()+" endseq" for s in df.caption]
t = Tokenizer()
t.fit_on_texts(texts)
v = len(t.word_index)+1
seq = pad_sequences(t.texts_to_sequences(texts),padding='post')

cnn = tf.keras.applications.InceptionV3(
    weights='imagenet',include_top=False,pooling='avg')

def feature(name):
    img = tf.keras.utils.load_img(
        os.path.join(path,"Images",name),target_size=(299,299))
    a = tf.keras.utils.img_to_array(img)
    a = tf.keras.applications.inception_v3.preprocess_input(a)
    return cnn.predict(a[None],verbose=0)[0]

f = np.array([feature(n) for n in df.image])
a = L.Input((2048,))
b = L.Input((seq.shape[1],))
x = L.Dense(256,activation='relu')(a)
y = L.Embedding(v,256,mask_zero=True)(b)
y = L.LSTM(256)(y)
out = L.Dense(v,activation='softmax')(L.Add()([x,y]))
m = tf.keras.Model([a,b],out)
m.compile(optimizer='adam',loss='sparse_categorical_crossentropy')

X,S,Y = [],[],[]
for i,s in enumerate(seq):
    words = s[s!=0]
    for j in range(1,len(words)):
        X.append(f[i])
        S.append(pad_sequences([words[:j]],maxlen=seq.shape[1],
                               padding='post')[0])
        Y.append(words[j])
m.fit([np.array(X),np.array(S)],np.array(Y),epochs=5)

caption = "startseq"
for _ in range(seq.shape[1]):
    s = pad_sequences(t.texts_to_sequences([caption]),
                      maxlen=seq.shape[1],padding='post')
    n = np.argmax(m.predict([f[:1],s],verbose=0))
    word = t.index_word.get(n,'endseq')
    if word == 'endseq': break
    caption += ' '+word
plt.imshow(plt.imread(os.path.join(path,"Images",df.image.iloc[0])))
plt.title(caption.replace("startseq",""))
plt.axis('off')
plt.show()
===============================================================================
6. Weather Forecasting Using LSTM
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras import Sequential,layers
from google.colab import files

uploaded = files.upload()
df = pd.read_csv(next(iter(uploaded)))
temp = df['meantemp'].dropna().values.reshape(-1,1)
plt.plot(temp)
plt.title("Daily Mean Temperature")
plt.show()

sc = MinMaxScaler()
z = sc.fit_transform(temp)
X = np.array([z[i-30:i] for i in range(30,len(z))])
y = z[30:]
n = int(len(X)*0.8)
m = Sequential([
    layers.LSTM(50,input_shape=(30,1)),
    layers.Dense(1)])
m.compile(optimizer='adam',loss='mse')
h = m.fit(X[:n],y[:n],epochs=20,validation_split=0.2)
p = m.predict(X[n:])
actual = sc.inverse_transform(y[n:])
pred = sc.inverse_transform(p)

plt.plot(actual,label='Actual')
plt.plot(pred,label='Predicted')
plt.title("Actual vs Predicted Temperature")
plt.legend()
plt.show()

s = z[-30:].copy()
future = []
for _ in range(7):
    v = m.predict(s.reshape(1,30,1),verbose=0)[0,0]
    future.append(v)
    s = np.vstack([s[1:],[[v]]])
print("Next 7 Days Temperature:")
print(sc.inverse_transform(np.array(future).reshape(-1,1)))
====================================================================
7. Medical Image Enhancement and Noise Removal
import cv2
import numpy as np
import matplotlib.pyplot as plt
from google.colab import files

u = files.upload()
img = cv2.imread(next(iter(u)),0)
img = cv2.resize(img,(512,512))

blur = cv2.GaussianBlur(img,(5,5),0)
median = cv2.medianBlur(img,5)
hist = cv2.equalizeHist(img)
clahe = cv2.createCLAHE(clipLimit=2.0,
                       tileGridSize=(8,8)).apply(img)
sharp = cv2.addWeighted(img,1.5,blur,-0.5,0)

images = [img,blur,median,hist,clahe,sharp]
titles = ['Original Image','Gaussian Blur','Median Filter',
          'Histogram Equalization','CLAHE','Sharpened Image']

plt.figure(figsize=(12,8))
for i in range(6):
    plt.subplot(2,3,i+1)
    plt.imshow(images[i],cmap='gray')
    plt.title(titles[i])
    plt.axis('off')
plt.tight_layout()
plt.show()
==========================================================
8. Edge-Based Object Boundary Detection – BSDS500
import cv2, numpy as np
import matplotlib.pyplot as plt
import urllib.request, tarfile
from glob import glob

url = ("https://www2.eecs.berkeley.edu/Research/Projects/"
       "CS/vision/grouping/BSR/BSR_bsds500.tgz")
urllib.request.urlretrieve(url,"bsds.tgz")
with tarfile.open("bsds.tgz") as f:
    f.extractall("/content",filter="data")

path = glob("/content/BSR/BSDS500/data/images/test/*.jpg")[0]
img = cv2.imread(path)
gray = cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
blur = cv2.GaussianBlur(gray,(5,5),1.4)
canny = cv2.Canny(blur,50,150)
sx = cv2.Sobel(blur,cv2.CV_64F,1,0)
sy = cv2.Sobel(blur,cv2.CV_64F,0,1)
sobel = cv2.convertScaleAbs(np.hypot(sx,sy))

images = [cv2.cvtColor(img,cv2.COLOR_BGR2RGB),
          gray,blur,canny,sobel]
titles = ['Original Image','Grayscale','Gaussian Blur',
          'Canny Edges','Sobel Edges']

plt.figure(figsize=(12,8))
for i in range(5):
    plt.subplot(2,3,i+1)
    plt.imshow(images[i],cmap='gray')
    plt.title(titles[i])
    plt.axis('off')
plt.tight_layout()
plt.show()
=========================================================================
9. Face Recognition Using CNN and OpenCV – LFW
import cv2
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt
from sklearn.datasets import fetch_lfw_people
from sklearn.model_selection import train_test_split

d = fetch_lfw_people(min_faces_per_person=20,resize=0.5)
x = d.images.astype('float32')/255
x = x[...,None]
a,b,c,e = train_test_split(x,d.target,test_size=0.2,
                            random_state=42,stratify=d.target)
h,w = x.shape[1:3]
L = tf.keras.layers
m = tf.keras.Sequential([
    L.Conv2D(32,3,activation='relu',input_shape=(h,w,1)),
    L.MaxPooling2D(),
    L.Conv2D(64,3,activation='relu'),
    L.MaxPooling2D(),L.Flatten(),
    L.Dense(128,activation='relu'),
    L.Dense(len(d.target_names),activation='softmax')])
m.compile(optimizer='adam',
    loss='sparse_categorical_crossentropy',
    metrics=['accuracy'])
hist = m.fit(a,c,epochs=30,validation_split=0.15)
print("Test Accuracy:",m.evaluate(b,e)[1])

p = m.predict(b[:6])
for i in range(6):
    plt.subplot(2,3,i+1)
    plt.imshow(b[i,:,:,0],cmap='gray')
    plt.title(d.target_names[np.argmax(p[i])])
    plt.axis('off')
plt.tight_layout()
plt.show()
===================================================================
10. Object Detection Using KITTI and YOLO
!pip install ultralytics -q

from ultralytics import YOLO
from IPython.display import Image,display
import glob

m = YOLO("yolov8n.pt")
m.train(data="kitti.yaml",epochs=10,
        imgsz=640,batch=16,device=0)

best = YOLO(str(m.trainer.best))
r = best.val(data="kitti.yaml",imgsz=640)
print("Precision:",r.box.mp)
print("Recall:",r.box.mr)
print("mAP 50:",r.box.map50)
print("mAP 50-95:",r.box.map)

img = glob.glob("/content/datasets/kitti/images/val/*")[0]
result = best.predict(img,conf=0.25,save=True)
display(Image(filename=str(result[0].save_dir)+"/"+
              img.split("/")[-1]))


