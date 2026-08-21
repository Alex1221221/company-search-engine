from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd

def calculator(dataframe1,query):
    if dataframe1.empty:
        dataframe1['score']=0.0
        return dataframe1
    dataframe_nou=dataframe1.copy()

    keyword=query.get("keywords",[])
    text_cautat=(" ".join(keyword) if keyword else query.get("query",""))
    vectorizator=TfidfVectorizer(stop_words='english')
    companii=dataframe_nou['text_cautare'].fillna("")
    matrice_tfidf=vectorizator.fit_transform(companii)
    query_nou=vectorizator.transform([text_cautat])
    scor=cosine_similarity(query_nou,matrice_tfidf).flatten()
    dataframe_nou['score']=(scor*100).round(2)
    dataframe_nou=dataframe_nou.sort_values(by='score',ascending=False)
    return dataframe_nou