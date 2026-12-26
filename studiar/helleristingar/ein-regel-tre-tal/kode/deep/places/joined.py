"""The places of the database: books and archives joined by place. place(d) gives a name and a country for every figure that lies in a place we can name; rule for the atlas: at least 30 clear figures with six to twelve limbs."""
import sys;sys.path.insert(0,'work')
import re,numpy as np,pandas as pd
def place(d):
    s=d.source.astype(str);t=d.site.astype(str);r=d.region.astype(str);P=pd.Series([None]*len(d),index=d.index,dtype=object);C=P.copy()
    def put(m,n,c): m=m&P.isna();P[m]=n;C[m]=c
    has=lambda x,p:x.str.contains(p,case=False,regex=True)
    nordic=d.country.isin(['SE','NO','DK','FI'])
    # Norway
    put(d.country.eq('NO')&has(t,r'hjemmeluft|kåfjord|amtmannsnes|storsteinen|\balta\b|bossekop|apana|bergbukten')|(s=='archive:altarockart'),'Alta','Norway')
    put(d.country.eq('NO')&(has(t,'vingen|brattebakken|hardbakken|vehammaren|vingeneset|elva|leitet|nedste|teigen|urane|bakkane')&d.lat.between(61.7,61.95)),'Vingen','Norway')
    put(d.country.eq('NO')&d.lat.between(61.7,61.95)&d.lon.between(5,5.6),'Vingen','Norway')
    put(d.country.eq('NO')&(has(t,'ausevik')|(d.lat.between(61.5,61.6)&d.lon.between(5.2,5.4))),'Ausevik','Norway')
    put(d.country.eq('NO')&has(t,'leirfall|hegre|stjørdal'),'Leirfall','Norway');put(d.country.eq('NO')&has(t,'bardal'),'Bardal','Norway')
    for a,b in (('Fredrikstad','fredrikstad|begby|borge lille|onsøy|huseby|kjenndalen'),('Sarpsborg','sarpsborg|skjeberg|hornes|hornnes|solberg|lundeby'),('Halden','halden|ystehede|berg,')): put(d.country.eq('NO')&has(t,b),a,'Norway')
    # Sweden by parish
    put(has(s,'namforsen')|has(t,'nämforsen'),'Nämforsen','Sweden')
    par=r.str.split('—').str[-1].str.strip().where(has(r,'—'),'');u=par+' | '+t
    for p in 'Tanum Tossene Askum Brastad Bro Kville Bottna Svenneby Svarteborg Skee Foss Lur Hogdal Lyse Bärfendal Kareby Tisselskog'.split():
        put(d.country.eq('SE')&(par.eq(p)|has(t,rf'\b{p}\b\s*(/|$|\d|,)')|(has(s,'baltzer|holmberg|aspeberget|stiftelsen')&has(t,rf'\b{p}\b')&~has(t,'&'))),p,'Sweden')
    put(d.country.eq('SE')&has(u,'boglösa|villberga|enköping|vårfrukyrka|litslena'),'Boglösa','Sweden');put(d.country.eq('SE')&has(u,r'\bborg\b|östra eneby|himmelstalund|ekenberg|norrköping'),'Norrköping','Sweden');put(d.country.eq('SE')&has(u,'simris|järrestad|östra nöbbelöv'),'Simrishamn','Sweden')
    # Russia, north
    put(has(t,'kanozero')|has(s,'kanozero-kamennyi7'),'Lake Kanozero','Russia');put(has(t,'chalmn'),'Chalmn-Varre','Russia');put(has(t,'white sea|zalavruga|besovy sledki'),'The White Sea','Russia');put(s.str.startswith('onega')|has(t,'lake onega'),'Lake Onega','Russia')
    # the Alps, France, Spain
    put(s.eq('mont-bego')|has(t,'mont bego|merveilles'),'Mont Bego','France');put(has(t,'naquane'),'Naquane','Italy');put(has(t,'foppe di nadro'),'Foppe di Nadro','Italy');put(s.eq('valcamonica')|has(t,'valcamonica'),'Valcamonica, other rocks','Italy');put(has(t,'minateda'),'Minateda','Spain')
    # Namibia by gorge
    b=t.str.extract(r"Brandberg — ([A-Za-z' ]+?)(?:\s*\d|$|/| Gorge)",expand=False)
    for g in b.dropna().value_counts().index: put(b.eq(g),f'{g}, the Brandberg','Namibia')
    # Asia
    put(s.eq('armenia-syunik')|has(t,'ukhtasar'),'Ukhtasar, Syunik','Armenia');put(has(t+r+s,'geghama'),'The Geghama Mountains','Armenia')
    for g in ('Thalpan','Ziyarat','Chilas','Thakot','Dadam Das','Gichi Nala','Ba Das Ost','Ba Das','Shing Nala','Gichoi Das','Hodar','Oshibat','Shatial','Mostar Nala','Gukona'): put(d.country.eq('PK')&t.eq(g)|(d.country.eq('PK')&has(t,rf'^{g}\b')),g,'Pakistan')
    put(s.eq('altai-kyzyl-kel'),'Kyzyl-Kel, the Altai','Russia');put(has(t,'kalbak-tash'),'Kalbak-Tash, the Altai','Russia');put(has(t,'minusinsk'),'The Minusinsk Basin','Russia');put(has(t,'mugur-sargol|ulug-khem'),'The upper Yenisei, Tuva','Russia');put(has(t,'shishkino'),'Shishkino, the Lena','Russia');put(has(t,'tomskaya'),'Tomskaya Pisanitsa','Russia');put(has(t,'lake baikal'),'Lake Baikal','Russia');put(has(t,'sikachi'),'Sikachi-Alyan, the Amur','Russia')
    # Australia and the Pacific
    put(has(t,'port hedland'),'Port Hedland','Australia');put(has(t,'depuch'),'Depuch Island','Australia');put(has(t+r,'murujuga|gum tree|skew valley|dampier'),'Murujuga','Australia');put(has(t,'gabarnmang'),'Nawarla Gabarnmang','Australia')
    # the Americas
    put(has(t,'owens valley')|(s.eq('steward-1929')&has(t,'owens|bishop|inyo|keeler|big pine|independence')),'The Owens Valley','United States');put(has(t,'lagomarsino'),'Lagomarsino','United States');put(has(t,'hurtado'),'The Hurtado Valley','Chile');put(has(t,'marcará'),'Marcará','Peru')
    return P,C
if __name__=='__main__':
    from deep import *
    d=everything();e=d[d.ok].copy();e['place'],e['land']=place(e);c=e.clear&e.k.between(6,12);g=pd.DataFrame({'n':e.groupby('place').size(),'clear':e[c].groupby('place').size(),'half0':e[c&(e.half2==0)].groupby('place').size(),'land':e.groupby('place').land.first(),'nland':e.groupby('place').land.nunique(),'lat':e.groupby('place').lat.median(),'lon':e.groupby('place').lon.median()}).fillna(0).sort_values('clear',ascending=False);print(g[g['clear']>=15].to_string());print((g['clear']>=30).sum(),(g['clear']>=40).sum())
    z=e[c&e.place.isna()].groupby(['source']).size().sort_values(ascending=False);print(z.head(25).to_string());print(e[c&e.place.isna()&e.country.isin(['SE','NO'])].site.value_counts().head(40).to_string())
