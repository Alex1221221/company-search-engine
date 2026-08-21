import pandas as pd
from google import genai
from google.genai import types
import json
from dotenv import load_dotenv
import warnings
warnings.filterwarnings("ignore")

load_dotenv()
client=genai.Client()

def ranking_llm(query_text,df_candidati):
    if df_candidati.empty:
        return df_candidati
    lista_companii=[]
    for _, row in df_candidati.iterrows():
        informatii_companie=row.get('description',row.get('summary',row.get('operational_name','')))
        lista_companii.append({'operational_name':row['operational_name'],
                               'info':str(informatii_companie)})

    prompt=f'''
        Interogarea utilizatorului este: "{query_text}"
        Analizeaza aceasta interogare si observa care este cu adevarat potrivita pentru aceasta cerinta.
        Lista companii:
        {json.dumps(lista_companii,ensure_ascii=False,indent=2)}
        Raspunde exclusiv cu un fisier tip obiect JSON cu structura
        {{
            "evaluari":[
            {{
                "operational_name":"Nume Companie",
                "is_relevant":true,
                "motiv":"Adauga explicatie"
            }}
            ]
        }}
        Daca firma nu ofera serviciile cerute seteaza 'is_relevant' la false
        '''
    try:
        raspuns=client.models.generate_content(model='gemini-3.6-flash',contents=prompt,config=types.GenerateContentConfig(response_mime_type="application/json"))
        date=json.loads(raspuns.text)
        evaluare=date.get('evaluari',[])
        df_evaluare=pd.DataFrame(evaluare)
        if not df_evaluare.empty and 'operational_name' in df_evaluare.columns:
            df_rezultat=df_candidati.merge(df_evaluare[['operational_name','is_relevant','motiv']],
                                           on='operational_name',
                                           how='left')
            df_rezultat['is_relevant']=df_rezultat['is_relevant'].fillna(True)
            return df_rezultat
    except Exception as e:
        print(f"Eroare la apelarea LLM: {e}")
    df_candidati=df_candidati.copy()
    df_candidati['is_relevant']=True
    return df_candidati
