#ID3.py
import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.feature_extraction import DictVectorizer
from sklearn.model_selection import train_test_split
from sklearn.tree import plot_tree

import pandas as pd
import numpy as np



# Wczytaj dane
def train_and_get_model():
    data = pd.read_csv("dataset_1_5.csv")
    data = data.dropna() 

    features_rest = ['pogoda','temperatura','stan_gleby','dojrzalosc','paliwo','kwartal','kiedy_ostatnio_byl_nawoz','stan_zdrowia']
    X = data[features_rest]
    y = data['czy_zbierac']

    # Zamień dane wejściowe (X) na listę słowników
    X_dict = X.to_dict(orient="records")

    # Użyj DictVectorizer do zamiany na liczby
    vec = DictVectorizer(sparse=False)
    X_vectorized = vec.fit_transform(X_dict)

    # Podziel dane i trenuj model
    X_train, X_test, y_train, y_test = train_test_split(X_vectorized, y, test_size=0.2, random_state=42)

    clf = DecisionTreeClassifier(criterion='entropy')
    clf.fit(X_train, y_train)

    # Wypisz drzewo decyzyjne jako tekst
    tree_rules = export_text(clf, feature_names=vec.get_feature_names_out())
    print(tree_rules)


    return clf, vec

def classify(instance_dict, model, vec):
    vect_instance = vec.transform([instance_dict])
    return model.predict(vect_instance)[0]



