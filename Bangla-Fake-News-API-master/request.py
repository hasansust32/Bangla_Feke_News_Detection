import pickle
import numpy as np
import re
import warnings
import string
from flask import Flask, jsonify, request
from flask import flash, redirect, render_template, request, session, abort
from flask_cors import CORS, cross_origin


def load_pickle(path):
    """Load a model pickled with scikit-learn 0.24.2 so it works on current scikit-learn."""
    with open(path, 'rb') as infile, warnings.catch_warnings():
        warnings.simplefilter('ignore')  # expected version-mismatch warning; handled below
        obj = pickle.load(infile)
    tfidf = getattr(obj, '_tfidf', None)
    if tfidf is not None and hasattr(tfidf, '_idf_diag'):
        tfidf.idf_ = np.asarray(tfidf._idf_diag.diagonal()).ravel()
        del tfidf._idf_diag
    if obj.__class__.__name__ == 'SVC' and not hasattr(obj, '_effective_probability'):
        obj._effective_probability = obj.probability
        n = len(obj.classes_)
        obj._num_iter = np.zeros(n * (n - 1) // 2, dtype=np.int32)
        obj.n_iter_ = obj._num_iter
    return obj

punctuation_list = ["।", "”", "“", "’"]
for p in string.punctuation.lstrip():
    punctuation_list.append(p)

def prediction(txt):
    tfidf_char = load_pickle("D:/01 Research/Fake News/API/tfidf_char_pkl")
    x = tfidf_char.transform([txt])
    # print(x.shape)
    clf = load_pickle("D:/01 Research/Fake News/API/model")
    y_pred = clf.predict(x)
    print(y_pred)
    return y_pred[0]


def clean(doc):
    for p in punctuation_list:
        doc = doc.replace(p, "")
    doc = re.sub(r'[\u09E6-\u09EF]', "", doc, re.DEBUG)  # replace digits
    # doc = doc.replace("\n", "")

    return doc


# with open("input.txt", 'r') as infile:
#     doc = ""
#     for line in infile:
#         doc = doc + line.replace("\n", "")


# txt = clean(doc)
# prediction(txt)

app = Flask(__name__)
CORS(app)

@app.route("/", methods=['POST'])
def predict():

    doc = request.json['data']
    #doc = request.form["news"]
    print(doc)
    txt = clean(doc)

    tfidf_char = load_pickle("D:/01 Research/Fake News/API/tfidf_char_pkl")
    x = tfidf_char.transform([txt])
    # print(x.shape)
    clf = load_pickle("D:/01 Research/Fake News/API/model")
    y_pred = clf.predict(x)
    output = "True News"

    if y_pred == 0:
        output = "Fake News"
    print(y_pred)
    ret = '{"prediction":' + output + '}'

    #return render_template('form.html',value= output)
    return jsonify(result=output)


# running REST interface, port=5000 for direct test
if __name__ == "__main__":
    app.run(debug=False, host='127.0.0.1', port=4000)
