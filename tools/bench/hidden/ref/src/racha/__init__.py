import argparse, calendar, collections, csv, datetime as dt, json, os, re, sqlite3, sys
class E(Exception): pass
S="""create table if not exists p(id integer primary key,nome text,desde text,ate text);create table if not exists g(id integer primary key,data text,descricao text,valor int,pagou int,imp text,fixo int,mes text);
create table if not exists d(g int,p int,v int,o int);create table if not exists pg(de int,para int,v int);create table if not exists f(id integer primary key,pagou int,valor int,descricao text,dia int,div text);create table if not exists m(mes text primary key);"""
def cents(s):
    if not re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d{1,2})?|\d+(,\d{1,2})?",s): raise E(f"valor inválido: {s}")
    a,_,b=s.replace(".","").partition(","); v=int(a)*100+int((b+"00")[:2])
    if v<=0: raise E("valor precisa ser maior que zero")
    return v
def day(s,fmt="%Y-%m-%d"):
    try: return dt.datetime.strptime(s,fmt).date().isoformat()
    except ValueError: raise E(f"data inválida: {s}")
def who(c,n):
    for r in c.execute("select * from p"):
        if r["nome"].casefold()==n.strip().casefold(): return r
    raise E(f"pessoa não existe: {n}")
def split(c,pagou,v,data,div):
    if div:
        w=[]
        for x in div.split(","):
            n,_,k=x.partition(":"); w.append((who(c,n)["id"],int(k or 1)))
    else: w=[(r["id"],1) for r in c.execute("select * from p where desde<=? and (ate is null or ate>?)",(data,data))]
    if not w: raise E("ninguém para dividir")
    t=sum(k for _,k in w); out=[[i,v*k//t] for i,k in w]; rest=v-sum(x for _,x in out)
    next((x for x in out if x[0]==pagou),out[0])[1]+=rest
    return out
def add(c,pagou,v,desc,data,div=None,imp=None,fixo=None,mes=None):
    if c.execute("select 1 from m where mes=?",(data[:7],)).fetchone(): raise E(f"mês fechado: {data[:7]}")
    p=who(c,pagou)["id"]; g=c.execute("insert into g(data,descricao,valor,pagou,imp,fixo,mes) values(?,?,?,?,?,?,?)",(data,desc,v,p,imp,fixo,mes)).lastrowid
    c.executemany("insert into d values(?,?,?,?)",[(g,i,x,o) for o,(i,x) in enumerate(split(c,p,v,data,div))])
def saldo(c):
    s={r["id"]:0 for r in c.execute("select id from p")}
    for r in c.execute("select pagou,valor from g"): s[r[0]]+=r[1]
    for r in c.execute("select p,v from d"): s[r[0]]-=r[1]
    for r in c.execute("select * from pg"): s[r[0]]+=r[2]; s[r[1]]-=r[2]
    return s
def run(c,a):
    nm={r["id"]:r["nome"] for r in c.execute("select * from p")}; k=(a.cmd,getattr(a,"sub",None))
    if k==("pessoa","add"):
        if any(n.casefold()==a.nome.casefold() for n in nm.values()): raise E("pessoa já existe")
        c.execute("insert into p(nome,desde) values(?,?)",(a.nome,day(a.desde) if a.desde else dt.date.today().isoformat()))
    elif k==("pessoa","sai"):
        r=who(c,a.nome)
        if saldo(c)[r["id"]]: raise E("saldo não é zero")
        c.execute("update p set ate=? where id=?",(dt.date.today().isoformat(),r["id"]))
    elif k==("gasto","add"): add(c,a.pagou,cents(a.valor),a.descricao,day(a.data) if a.data else dt.date.today().isoformat(),a.dividir)
    elif k==("gasto","apagar"):
        r=c.execute("select data from g where id=?",(a.id,)).fetchone()
        if not r: raise E("gasto não existe")
        if c.execute("select 1 from m where mes=?",(r[0][:7],)).fetchone(): raise E("mês fechado")
        c.execute("delete from g where id=?",(a.id,)); c.execute("delete from d where g=?",(a.id,))
    elif k==("gasto","lista"):
        o=[dict(id=r["id"],data=r["data"],descricao=r["descricao"],valor_centavos=r["valor"],pagou=nm[r["pagou"]],divisao={nm[x["p"]]:x["v"] for x in c.execute("select * from d where g=? order by o",(r["id"],))}) for r in c.execute("select * from g order by data,id") if not a.mes or r["data"][:7]==a.mes]
        print(json.dumps(o,ensure_ascii=False) if a.json else "\n".join(map(str,o)))
    elif k==("fixo","add"): who(c,a.pagou); c.execute("insert into f(pagou,valor,descricao,dia,div) values(?,?,?,?,?)",(a.pagou,cents(a.valor),a.descricao,a.dia,a.dividir))
    elif k==("fixo","lancar"):
        y,m=map(int,a.mes.split("-"))
        for r in c.execute("select * from f").fetchall():
            if not c.execute("select 1 from g where fixo=? and mes=?",(r["id"],a.mes)).fetchone(): add(c,r["pagou"],r["valor"],r["descricao"],f"{a.mes}-{min(r['dia'],calendar.monthrange(y,m)[1]):02}",r["div"],fixo=r["id"],mes=a.mes)
    elif a.cmd=="pagar": c.execute("insert into pg values(?,?,?)",(who(c,a.de)["id"],who(c,a.para)["id"],cents(a.valor)))
    elif a.cmd=="saldo":
        o=[dict(pessoa=nm[i],saldo_centavos=v) for i,v in saldo(c).items()]; print(json.dumps(o,ensure_ascii=False) if a.json else "\n".join(f"{x['pessoa']} {x['saldo_centavos']/100:.2f}" for x in o))
    elif a.cmd=="acerto":
        s=saldo(c); o=[]
        while any(s.values()):
            lo=min(s,key=s.get); hi=max(s,key=s.get); v=min(-s[lo],s[hi]); s[lo]+=v; s[hi]-=v; o.append(dict(de=nm[lo],para=nm[hi],valor_centavos=v))
        print(json.dumps(o,ensure_ascii=False) if a.json else o)
    elif a.cmd=="fechar": c.execute("insert or ignore into m values(?)",(a.mes,))
    elif a.cmd=="importar":
        seen=collections.Counter(r[0] for r in c.execute("select imp from g where imp is not null")); here=collections.Counter()
        try: rows=list(csv.reader(open(a.arq,encoding="utf-8-sig"),delimiter=";"))
        except OSError as e: raise E(str(e))
        for n,r in enumerate(rows[1:],2):
            try:
                d,desc,v,p=r; d=day(d,"%d/%m/%Y"); v=cents(v); q=who(c,p)["id"]
                key=f"{d}|{desc}|{v}|{q}"; here[key]+=1
                if here[key]>seen[key] and not c.execute("select 1 from m where mes=?",(d[:7],)).fetchone(): add(c,p,v,desc,d,imp=key)
            except (E,ValueError) as e: raise E(f"linha {n}: {e}")
def main():
    P=argparse.ArgumentParser(); s=P.add_subparsers(dest="cmd",required=True)
    def sub(n,**k): return s.add_parser(n).add_subparsers(dest="sub",required=True)
    p=sub("pessoa"); x=p.add_parser("add"); x.add_argument("nome"); x.add_argument("--desde"); p.add_parser("sai").add_argument("nome")
    g=sub("gasto"); x=g.add_parser("add"); [x.add_argument(o,required=o in("--pagou","--valor","--descricao")) for o in("--pagou","--valor","--descricao","--data","--dividir")]
    g.add_parser("apagar").add_argument("id",type=int); x=g.add_parser("lista"); x.add_argument("--mes"); x.add_argument("--json",action="store_true")
    f=sub("fixo"); x=f.add_parser("add"); [x.add_argument(o) for o in("--pagou","--valor","--descricao","--dividir")]; x.add_argument("--dia",type=int); f.add_parser("lancar").add_argument("--mes",required=True)
    x=s.add_parser("pagar"); [x.add_argument(o,required=True) for o in("--de","--para","--valor")]
    for n in("saldo","acerto"): s.add_parser(n).add_argument("--json",action="store_true")
    s.add_parser("importar").add_argument("arq"); s.add_parser("fechar").add_argument("--mes",required=True)
    a=P.parse_args(); c=sqlite3.connect(os.environ["RACHA_DB"]); c.row_factory=sqlite3.Row; c.executescript(S)
    try:
        with c: run(c,a)
    except E as e: print(f"erro: {e}",file=sys.stderr); return 1
    return 0
def cli(): sys.exit(main())
