import pandas as pd

def incarca_datele():
    df=pd.read_json('companies.jsonl',lines=True)

    def functie_text(rand):
        parte=[rand.get("operational_name",""),
               rand.get("description",""),
               rand.get("address","")]
        for coloana in ["core_offerings","business_model"]:
            val=rand.get(coloana)
            if isinstance(val,list):
                parte.extend(val)
        naics=rand.get("primary_naics")
        if isinstance(naics,dict):
            parte.append(naics.get("label",""))
        return " ".join(str(x).strip() for x in parte if pd.notna(x) and str(x).strip())
    df["text_cautare"]=df.apply(functie_text,axis=1)
    return df
