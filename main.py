from citire_pregatire import *
from analyzer import *
from filtru import *
from tfidf import *
import pandas as pd
from llm_analyzer import ranking_llm

queries=["Logistic companies in Romania",
    "Public software companies with more than 1,000 employees.",
    "Food and beverage manufacturers in France",
    "Companies that could supply packaging materials for a direct-to-consumer cosmetics brand",
    "Construction companies in the United States with revenue over $50 million",
    "Pharmaceutical companies in Switzerland",
    "B2B SaaS companies providing HR solutions in Europe",
    "Clean energy startups founded after 2018 with fewer than 200 employees",
    "Fast-growing fintech companies competing with traditional banks in Europe.",
    "E-commerce companies using Shopify or similar platforms",
    "Renewable energy equipment manufacturers in Scandinavia",
    "Companies that manufacture or supply critical components for electric vehicle battery production"]
def rankings(dataframe,text_interogare,top_n=5):
    query=analyzer(text_interogare)

    dataframe_filtrat=filtrare_companii(dataframe,query)
    dataframe_candidat=calculator(dataframe_filtrat,query)

    dataframe_candidat=dataframe_candidat[dataframe_candidat['score']>0]

    dataframe_candidat=dataframe_candidat.drop_duplicates(subset=['operational_name'])
    dataframe_candidat=dataframe_candidat.sort_values(by='score',ascending=False)
    if dataframe_candidat.empty:
        return query,dataframe_candidat
    dataframe_evaluat=ranking_llm(text_interogare,dataframe_candidat.head(15))
    dataframe_final=dataframe_evaluat[dataframe_evaluat['is_relevant']==True]
    return query,dataframe_final.head(top_n)


    return query,dataframe_candidat.head(top_n)
def functie_afisare(query,top_matches):
    print(f"Filtre extrase: {query.get('filters',{})}")
    print(f"Keywords extrase: {query.get('keywords',[])}")
    print(f"Complexitate: {query.get('complexitate',[])}")
    print("-"*85)
    if top_matches.empty:
        print("Nicio companie nu este potrivita pentru ca nu a trecut de filtrele aferente!")
    else:
        coloane=[c for c in ['operational_name','address','employee_count','revenue','is_public','score'] if c in top_matches.columns]
        df_display=top_matches[coloane].copy()
        print(df_display.to_string(index=False))
        print(f"\nBest match: {df_display.iloc[0]['operational_name']} (Scor: {df_display.iloc[0]['score']})")
        if len(df_display)>1:
            print(f"Lowest Match(din Top{len(df_display)}): {df_display.iloc[-1]['operational_name']} (Scor: {df_display.iloc[-1]['score']})")
        print("\n")


if __name__=="__main__":
    print("Incarcare date din fisierul companies.jsonl...")
    dataframe_companii=incarca_datele()
    print(f"Total de companii incarcate: {len(dataframe_companii)}\n")
    for index,text in enumerate(queries,1):
        print("-"*150)
        print(f"Query: {index}: {text}")
        print("-"*150)

        query_structurat,top_matches=rankings(dataframe_companii,text)
        functie_afisare(query_structurat,top_matches)
    print("-"*150)
    print("Acum introducem cautare personalizata!")
    print("-"*150)
    while True:
        query_utilizator=input("Introdu o interogare sau un exit/quit pentru a iesi: ").strip()
        if query_utilizator.lower() in ['exit','leave','iesire','iesi','quit']:
            print("Am oprit cautarea!")
            break
        if not query_utilizator:
            continue
        print("\n" + "-" * 150)
        print(f"Cautare: {query_utilizator}")
        print("-" * 150)
        query_structurat,top_matches=rankings(dataframe_companii,query_utilizator,top_n=5)
        functie_afisare(query_structurat,top_matches)

