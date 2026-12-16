"""Teste da app com dados simulados: com aviso, sem avisos, IPMA em baixo (primeira abertura e com dados guardados), avisos municipais em baixo.
Uso: python3 testes/falhas.py [pasta da app]."""
import json,sys,threading,functools,http.server,datetime as D,os,shutil
from playwright.sync_api import sync_playwright
RAIZ=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)));SAI=os.environ.get('IMAGENS')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=RAIZ));threading.Thread(target=srv.serve_forever,daemon=True).start();URL=f'http://localhost:{srv.server_port}/'
n=D.datetime.now();iso=lambda h:(n+D.timedelta(hours=h)).strftime('%Y-%m-%dT%H:%M:00')
AV=lambda lv:[{'idAreaAviso':a,'awarenessTypeName':'Precipitação','awarenessLevelID':lv,'startTime':iso(-1),'endTime':iso(9),'text':'Aviso simulado'} for a in ('BRG','VCT','PTO','VRL')]
E={'ipma':'ok','lv':'yellow','mun':True};C={'access-control-allow-origin':'*'}
def rota(r):
    u=r.request.url
    if 'warnings_www' in u:return r.fulfill(json=AV(E['lv']),headers=C) if E['ipma']=='ok' else r.abort()
    if 'avisos.json' in u:return r.fulfill(json={'atualizado':iso(-2),'avisos':[]}) if E['mun'] else r.abort()
    return r.continue_() if u.startswith(URL) else r.abort()
erros=[]
def conf(c,t):
    print(('ok    ' if c else 'FALHA ')+t)
    if not c:erros.append(t)
with sync_playwright() as p:
    ch=shutil.which('google-chrome');b=p.chromium.launch(**({'executable_path':ch} if ch else {}),args=['--no-sandbox'])
    def novo():
        g=b.new_context(viewport={'width':390,'height':844},service_workers='block',locale='pt-PT').new_page();g.on('pageerror',lambda e:erros.append(str(e)));g.route('**/*',rota);return g
    def le(g,nome):
        g.goto(URL);g.wait_for_timeout(2500);g.evaluate('instalarFechado=true;fecharModal()');casa=g.inner_text('#main');SAI and g.screenshot(path=f'{SAI}/app_{nome}_inicio.png')
        g.evaluate("go('warn')");g.wait_for_timeout(200);SAI and g.screenshot(path=f'{SAI}/app_{nome}.png');t=g.inner_text('#main')
        g.evaluate('abrirAvisos()');m=g.inner_text('#modal');g.evaluate('fecharModal()');return casa,t,m
    VERDE='Sem avisos ativos'
    g=novo();c,t,m=le(g,'aviso');conf('Aviso Amarelo' in t and VERDE not in t,'aviso do IPMA aparece')
    E['ipma']='falha';c,t,m=le(g,'guardado');conf('Aviso Amarelo' in t and 'dados guardados' in t and 'dados guardados' in c,'IPMA em baixo com dados guardados: mostra o aviso e a hora');
    g=novo();c,t,m=le(g,'indisponivel');conf(VERDE not in t+m and 'indisponíveis' in t and 'indisponíveis' in m,'IPMA em baixo na primeira abertura: indisponível, nunca verde')
    g.evaluate("setLang('ur')");g.wait_for_timeout(600);conf('undefined' not in g.inner_text('#main'),'urdu sem falhas')
    E.update(ipma='ok',lv='green');g=novo();c,t,m=le(g,'sem_avisos');conf(VERDE in t,'sem avisos e fontes a responder: verde')
    E['ipma']='falha';c,t,m=le(g,'guardado_sem');conf(VERDE not in t+m and 'dados guardados' in c,'dados guardados sem avisos: não fica verde')
    E.update(ipma='ok',mun=False);g=novo();c,t,m=le(g,'mun');conf(VERDE not in t and 'avisos municipais' in t,'avisos municipais em baixo: diz que falharam');b.close()
print(f'{len(erros)} falha(s)',erros);sys.exit(bool(erros))
