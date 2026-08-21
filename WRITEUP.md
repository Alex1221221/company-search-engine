Documentatie Proiect:
    
Sistemul realizeaza cautarea, filtrarea si re-clasificarea (re-ranking) companiilor pe baza interogarilor in limbaj natural. Proiectul foloseste o abordare hibrida: aplica mai intai un filtru determinist pe atribute structurate (tara, industrie, cifra de afaceri, numar de angajati) si un algoritm de scoring primar, urmat de o validare semantica avansata realizata de LLM (gemini-3.6-flash).
    
ARHITECTURA PROIECTULUI:

1.Incarca Datele:Proiectul primeste un fisier tip jsonl si il incarca intr-un dataframe cu ajutorul librariei pandas

2.Parser-ul intern extrage filtre exact sub forma unui dictionar si a unor liste pentru o mai buna recunoastere a propozitiilor la nivelul cuvintelor cheie

3.Filtrare si Scoring Determinist:Sunt eliminate cuvintele care nu respecta conditiile impuse,se calculeaza un scor bazat pe suprapunearea cuvintelor cheie

4.Re-evaluare cu ajutorul LLM-ului:Candidatii la solutie sunt trimisi catre gemini-3.6-flash si acesta returneaza un raspuns structurat pe baza unui fisier .json

5.Daca apelul API-ului introdus ulterior in cod prin fisierul llm_analyzer.py esueaza sau intampina erori,
sistemul executa re-incercari automate fara a bloca intreaga executie

Interactiuni fisiere:
main.py citeste datele din citire_pregatire.py

cand utilizatorul introduce o interogare,functiile din fisierul analyzer.py le transforma intr-un dictionar structurat

filtru.py aplica filtrele booleane pe dataframe-ul aferent

tfidf.py acest fisier genereaza scorul de relevanta lexicala

llm_analyzer.py valideaza semantica primilor 15 candidati

Ulterior dupa analizarea tutoror query-urilor din cod,sistemul asteapta input-ul utilizatorului pana cand acesta introduce propriul query sau scrie exit/leave/quit astfel rularea se opreste

--Optimizari--

Am optimizat sistemul in principal pentru viteza si cost-eficienta,insa datorita folosirii api-ului gemini sistemul necesita optimizari la incarcarea datelor mari. Daca nu as fi utilizat un llm,atunci sistemul ar fi fost mult mai rapid dar ar fi avut erori de acuratete atunci cand analizam companiile furnizate de sistem.

--Trade-offs--

Am folosit Regex si dictionare in fisierul analyzer.py pentru extragerea filtrelor.De aceea, timpul de parsare este instant si costul este 0,insa expresiile complexe sau cu formulari atipice scapa parser-ului

Am folosit TF-IDF in loc de embeddings dense,astfel incat acest sistem depinde de potrivirea exacta a termenilor,insa nu necesita infrasctructura complexa sau baze de date vectoriale externe,insa necompatibilitatea semantica ale TF-IDF sunt compesate de llm.

Am tratat valorile lipsa in fisierul filtru.py,iar daca o companie are valori lipsa la una sau mai multe proprietati functia din filtru.py returneaza True.Daca unele companii au date incomplete aceste nu vor fi eliminate complet,totusi acesta este un dezavantaj pentru ca pot ajunge in etapa de re-ranking a llm-ului si pot consuma token-uri degeaba

--Analizarea erorilor--

Pe parcursul proiectului am intampinat numeroase erori,dar aici voi lasa unele erori care au ramas,acestea fiind de ranking si nu de compilare.

Query: Food and beverage manufacturers in France

Sistemul analizeaza interogarile cu filtre prea stricte pe date incomplete, de exemplu: Daca nicio companie din setul de date nu este setat explicit codul de tara fr combinar cu industriile food/beverage,filtrul determinist elimina toti candidatii inainte de etapa de TF-IDF/LLM

--Scaling--

Daca sistemul ar trebui sa proceseze 100,000 de companii per interogare in loc de aproximativ 500 avem urmatoarele optiuni:

1.Migrarea catre o baza de date indexata,de exemplu PostgreSQL,deoarece filtrarea si cautarea TF-IDF in Pandas vor deveni ineficiente

2.Inlocuirea TF-IDF cu Dense Vector Search: Am genera embeddings pentru descrierile companiilor si le am stoca intr-o baza de date vectoriala


Failure Modes: Daca o descriere a unei companii este ambigua llm-ul ar putea seta is_relevant la true si inventa o explicatie in campul motiv.
Date lipsta permise de filtru.Deoarece pd.isna() returneaza true in filtru.py,o companie fara numar de angajati completat poate trece de filtrul employee_count si poate primi un scor mai mare de la sistem pe baza numelui,pacalind clasamentul.

Unde functioneaza bine: Pe interogari cu filtre structurate clare
Urmatoarele etape:

Trecerea de la TF-IDF la un model de embeddings