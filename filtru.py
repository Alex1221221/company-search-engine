
import pandas as pd


Cod_Tari={
    'romania':['ro'],
    'germany':['de'],
    'france':['fr'],
    'united states':['us','usa','sua'],
    'switzerland':['ch'],
    'scandinavia':['se','no','dk','fi'],
    'europe':['ro','de','fr','ch','es','fi','se','no','dk','nl','be','it','at','gb','uk']
}
def filtrare(valoare_companie,valoare_target,op):
    if pd.isna(valoare_companie):
        return True
    if op=='>':
        return valoare_companie>valoare_target
    elif op=='>=':
        return valoare_companie>=valoare_target
    elif op=='<':
        return valoare_companie<valoare_target
    elif op=='<=':
        return valoare_companie<=valoare_target
    elif op=='==':
        return valoare_companie==valoare_target
    return True
def filtrare_companii(df,query):
    filtre=query.get('filters',{})
    df_filtru=df.copy()
    if 'is_public' in filtre:
        df_filtru=df_filtru[df_filtru['is_public']==filtre['is_public']]
    if 'employee_count' in filtre:
        op=filtre['employee_count']['operator']
        val=filtre['employee_count']['value']
        df_filtru=df_filtru[df_filtru['employee_count'].apply(lambda x:filtrare(x,val,op))]
    if 'revenue' in filtre:
        op=filtre['revenue']['operator']
        val=filtre['revenue']['value']
        df_filtru=df_filtru[df_filtru['revenue'].apply(lambda x:filtrare(x,val,op))
        ]
    if 'year_founded' in filtre:
        op=filtre['year_founded']['operator']
        val=filtre['year_founded']['value']
        df_filtru=df_filtru[df_filtru['year_founded'].apply(lambda x:filtrare(x,val,op))]
    locatii_dorite=filtre.get('countries',[])+filtre.get('regions',[])
    if locatii_dorite:
        cod=set()
        for loc in locatii_dorite:
            loc_lower=loc.lower()
            cod.update(Cod_Tari.get(loc_lower,[loc_lower]))
        def potrivire(adresa):
            if pd.isna(adresa):
                return True
            if isinstance(adresa,dict):
                c=str(adresa.get('country_code','')).lower()
                r=str(adresa.get('region_name','')).lower()
                t=str(adresa.get('town','')).lower()
                return c in cod or any(c1 in r or c1 in t for c1 in locatii_dorite)
            elif isinstance(adresa,str):
                adresa_lower=adresa.lower()
                return any(c1 in adresa_lower for c1 in cod) or any(l.lower() in adresa_lower for l in locatii_dorite)
            return True
        df_filtru=df_filtru[df_filtru['address'].apply(potrivire)]
    return df_filtru
