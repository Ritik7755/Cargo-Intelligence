import json, numpy as np, tensorflow as tf
from tensorflow.keras import layers
from sklearn.metrics import classification_report

load = lambda s: tf.keras.utils.image_dataset_from_directory(
    "images", validation_split=.2, subset=s, seed=1, image_size=(224,224))
train, val = load("training"), load("validation")
names = train.class_names
base = tf.keras.applications.MobileNetV2(input_shape=(224,224,3), include_top=False, pooling="avg")
base.trainable = False
model = tf.keras.Sequential([
    layers.Input((224,224,3)), layers.RandomFlip("horizontal"), layers.RandomRotation(.1),
    layers.Rescaling(1/127.5, offset=-1), base, layers.Dropout(.3),
    layers.Dense(len(names), activation="softmax")])
model.compile("adam", "sparse_categorical_crossentropy", metrics=["accuracy"])
model.fit(train, validation_data=val, epochs=10)
y, p = [], []
for x, t in val:
    y += list(t.numpy()); p += list(np.argmax(model.predict(x, verbose=0),1))
rep = classification_report(y,p,labels=range(len(names)),target_names=names,zero_division=0)
print(rep); open("image_report.txt","w").write(rep)
model.save("damage_model.keras"); json.dump(names, open("classes.json","w"))
   