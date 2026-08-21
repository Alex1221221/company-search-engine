import re


Industrie={
    "software":["software"],
    "technology":["technology"],
    "logistics":["logistics","logistic","freight","freight forwarding","supply chain"],
    "construction":["construction","contractor"],
    "pharmaceutical":["pharmaceutical","pharmaceuticals","pharma"],
    "fintech":["fintech","financial technology"],
    "food":["food","food manufacturing","food manufacturer"],
    "beverage":["beverage","beverages"],
    "clean_energy":["clean energy","clean technology","cleantech"],
    "renewable_energy":["renewable energy","renewable technology","renewabletech","renewables"],
    "ecommerce":["e-commerce","ecommerce","online retail"],
    "automotive":["automotive","automotives"],
    "cosmetics":["cosmetics","cosmetic"],
    "packaging":["packaging","packaging materials"],
}
Tari={
    "romania":"Romania",
    "germany":"Germany",
    "france":"France",
    "switzerland":"Switzerland",
    "poland":"Poland",
    "italy":"Italy",
    "spain":"Spain",
    "serbia":"Serbia",
    "united states":"United States",
    "usa":"United States",
    "us":"United States",
    "united kingdom":"United Kingdom",
    "uk":"United Kingdom",
    "ukr":"Ukraine",
    "ukraine":"Ukraine",
    "sweden":"Sweden",
    "norway":"Norway",
    "denmark":"Denmark",
    "finland":"Finland",
    "netherlands":"Netherlands",
    "belgium":"Belgium",
    "australia":"Australia",
    "austria":"Austria",
}
Regiuni={
    "europe":"Europe",
    "scandinavia":"Scandinavia",
    "nordics":"Nordics"
}
modele_business={
    "b2b":["b2b","business to business"],
    "b2c":["b2c","business to customer","business-to-customer","direct-to-consumer","dtc"],
    "saas":["saas","software as a service","software-as-a-service"],
    "startup":["startup","startups"],
    "marketplace":["marketplace","marketplaces"]
}

def contains_phrase(query,phrase):
    return re.search(r"\b"+re.escape(phrase.lower())+r"\b",query) is not None

def industry_finder(query):
    industries=[]
    for industry,keywords in Industrie.items():
        for keyword in keywords:
            if contains_phrase(query,keyword):
                industries.append(industry)
                break
    return industries

def location_finder(query):
    locations=[]
    regions=[]
    for keyword,country in Tari.items():
        if contains_phrase(query,keyword):
            locations.append(country)
    for keyword,region in Regiuni.items():
        if contains_phrase(query,keyword):
            regions.append(region)
    return{
        "countries":list(dict.fromkeys(locations)),
        "regions":list(dict.fromkeys(regions))
    }

def business_model_finder(query):
    businesses=[]
    for model,keywords in modele_business.items():
        for keyword in keywords:
            if contains_phrase(query,keyword):
                businesses.append(model)
                break
    return businesses

def status_finder(query):
    public=[
        "public company",
        "public companies",
        "publicly traded",
        "publicly listed",
        "public"
    ]
    private=[
        "private company",
        "private companies",
        "privately traded",
        "privately listed",
        "privately held",
        "private"
    ]
    for word in public:
        if contains_phrase(query,word):
            return True
    for word in private:
        if contains_phrase(query,word):
            return False

    return None

def employee_finder(query):
    pattern=[(r"(more than|over|above)\s+([\d,]+)\s+employees?",">"),
             (r"(at least)\s+([\d,]+)\s+employees?",">="),
             (r"(fewer than|less than|under|below)\s+([\d,]+)\s+employees?","<"),
              (r"(at most)\s+([\d,]+)\s+employees?","<=")]
    for pat,operator in pattern:
        gasire=re.search(pat,query)
        if gasire:
            valoare=int(gasire.group(2).replace(',',''))
            return {
                "operator":operator,
                "value":valoare
            }
    return None

def revenue_finder(query):
    pattern=(r"revenue\s+"
             r"(over|above|more than|at least|under|below|less than)"
             r"\s+\$?([\d,.]+)\s*"
             r"(million|billion|m|b)?")
    perfect_match=re.search(pattern,query)
    if not perfect_match:
        return None
    operator1=perfect_match.group(1)
    numar=float(perfect_match.group(2).replace(',',''))
    multiplicare=perfect_match.group(3)
    if multiplicare in ['million','m']:
        numar=numar*1_000_000
    elif multiplicare in ['billion','b']:
        numar=numar*1_000_000_000
    if operator1 in ['over','above','more than']:
        operator = '>'
    elif operator1 == 'at least':
        operator='>='
    elif operator1 in ['under','below','less than']:
        operator='<'
    else:
        operator=None
    return{
        "operator":operator,
        "value":int(numar),
        "currency":"USD"
    }

def constraint_finder(query):
    pattern=[(r"founded\s+after\s+(\d{4})",">"),
             (r"founded\s+before\s+(\d{4})","<"),
             (r"founded\s+in\s+(\d{4})","="),
             ]
    for pat,operator in pattern:
        perfect_match=re.search(pat,query)
        if perfect_match:
            return{
                "operator":operator,
                "value":int(perfect_match.group(1))
            }
    return None
def keywords_finder(query):
    key=[
        "supply","supplier","suppliers",
        "manufacture","manufacturer","manufacturers","manufacturing",
        "packaging","packagings","packaging materials","cosmetics","cosmetics brands",
        "hr solutions","traditional banks","fast-growing",
        "electric vehicle","electric vehicles","battery production",
        "shopify","similar platforms"
    ]
    result=[]
    for k in key:
        if contains_phrase(query,k):
            result.append(k)
    return result

def ranking_complexity(filters,keywords):
    nr_filtre=len(filters)
    nr_keywords=len(keywords)
    if nr_filtre>=2 and nr_keywords==0:
        return "low"
    if nr_filtre>=1 and nr_keywords<=2:
        return "medium"
    return "high"




def analyzer(query):
    query=query.lower().strip()
    filtre={}
    location=location_finder(query)
    if location['countries']:
        filtre['countries']=location['countries']
    if location['regions']:
        filtre['regions']=location['regions']
    industries=industry_finder(query)
    if industries:
        filtre['industries']=industries
    bs=business_model_finder(query)
    if bs:
        filtre['businesses']=bs
    status=status_finder(query)
    if status is not None:
        filtre['is_public']=status
    employee=employee_finder(query)
    if employee:
        filtre['employee_count']=employee
    revenue=revenue_finder(query)
    if revenue:
        filtre['revenue']=revenue
    year=constraint_finder(query)
    if year:
        filtre['year_founded']=year
    keywords=keywords_finder(query)
    complexity=ranking_complexity(filtre,keywords)
    return{"query":query,
           "filters":filtre,
           "keywords":keywords,
           "complexity":complexity
           }









