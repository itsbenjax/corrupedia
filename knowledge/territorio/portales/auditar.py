"""Consulta acotada de portadas municipales. Solo escribe proyecciones."""
import argparse
import csv
import hashlib
import ipaddress
import json
import re
import socket
import threading
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
AGENT = "CorrupediaResearch/1.0"
DATE = r"\d{2}[-‐]\d{2}[-‐]{year}"
SII_URL = {
    2024: "https://www.sii.cl/destacados/reavaluo/2024/calendario_exhibicion_roles.pdf",
    2025: "https://www.sii.cl/destacados/reavaluo/2025/calendario_exhibicion_2025.pdf",
}
BLOCKED = {"portaltransparencia.cl", "camara.cl"}
SOCIAL = {"facebook.com", "instagram.com", "linkedin.com", "tiktok.com", "twitter.com",
          "x.com", "youtube.com", "youtu.be", "wa.me", "whatsapp.com", "flickr.com",
          "google.com", "google.cl"}
CROSS_DOMAIN = {"portaltransparencia.cl", "mercadopublico.cl", "minvu.cl", "insico.cl",
                "sanpedrodeatacamatransparente.cl", "municurico.cl", "lotatransparente.cl",
                "munitucapel.cl", "recoletatransparente.cl"}
DISCARDED_LINKS = {
    ("actos", "/subasta-publica-vehiculos-daem-decreto-alcaldicio-exento-no-2721/"),
    ("transferencias", "/project/plan-de-accion-comunal-de-cambio-climatico-de-san-pedro-de-atacama/"),
}
NAME_ALIASES = {
    "calera": ("la calera",),
    "marchihue": ("marchigue",),
    "paiguano": ("paihuano",),
    "treguaco": ("trehuaco",),
    "isla de pascua": ("rapa nui", "rapanui"),
    "aysen": ("puerto aysen",),
    "cabo de hornos": ("puerto williams",),
    "coihaique": ("coyhaique",),
    "natales": ("puerto natales",),
    "santiago": ("santiago de chile",),
    "san vicente": ("san vicente de tagua tagua",),
    "llaillay": ("llayllay", "llay llay"),
    "o higgins": ("ohiggins",),
}
FAMILIES = {
    "transparencia": r"(?:^| )transparencia(?: activa| municipal)?(?:$| )",
    "cuenta_publica": r"\bcuentas? publicas?\b",
    "actos": r"\b(actas?(?: del? concejo| municipales?)?|decretos? (?:alcaldicios?|municipales?)|actos y resoluciones)\b",
    "obras": r"\b(obras municipales|direccion (?:de )?obras|permiso[s]? de edificacion|dom en linea|cartera de proyectos|obras en ejecucion)\b",
    "remuneraciones": r"\b(remuneraciones|personal y remuneraciones|escala de sueldos)\b",
    "compras": r"\b(compras publicas|mercado publico|licitaciones|adquisiciones|ordenes de compra)\b",
    "presupuesto": r"\bpresupuesto(?: municipal)?\b",
    "ejecucion": r"\bejecucion presupuestaria\b",
    "transferencias": r"\b(transferencias(?: de fondos publicos)?|subvenciones municipales)\b",
    "dotacion": r"\b(dotacion|personal de planta|personal a contrata|personal a honorarios|planta municipal)\b",
}

def normalize(value):
    plain = unicodedata.normalize("NFKD", value.lower()).encode("ascii", "ignore").decode()
    return " ".join(re.findall(r"[a-z0-9]+", plain))

def digest(value):
    data = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(data.encode()).hexdigest()

def padron(path):
    with open(path, encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    key = "municipio_cut" if "municipio_cut" in rows[0] else "cut_municipalidad"
    return [row for row in rows if row["cut"] == row[key]]

def calendar(path, year, municipalities):
    from pypdf import PdfReader
    names = {}
    for row in municipalities:
        name = normalize(row["comuna"])
        for name in (name, *NAME_ALIASES.get(name, ())):
            # Los nombres exactos del padrón prevalecen sobre alias.
            names.setdefault(name, row["cut"])
    for row in municipalities:
        names[normalize(row["comuna"])] = row["cut"]
    date = DATE.replace("{year}", str(year))
    expression = re.compile(r"^(.+?)[ \t]+(?:" + date + r"[ \t]+){3}" + date + r"[ \t]*(.*)$", re.M)
    candidates = {}
    unmapped = []
    rows = 0
    for page, item in enumerate(PdfReader(path).pages[:5], 1):
        for match in expression.finditer(item.extract_text()):
            rows += 1
            name, label = match.groups()
            label = label.strip()
            cut = names.get(normalize(name))
            if not cut:
                unmapped.append({"nombre_sii": name, "pagina": page})
                continue
            if cut in candidates:
                raise ValueError(f"Calendario {year}: candidato duplicado para {cut}")
            url = ""
            if re.fullmatch(r"(?:https?://)?[a-z0-9][a-z0-9.-]+\.[a-z]{2,}(?:/[^\s]*)?", label, re.I):
                url = "https://" + re.sub(r"^https?://", "", label, flags=re.I)
            candidates[cut] = dict(url=url, fuente=f"portales-sii-{year}", pagina=page,
                                   rotulo=label, nombre_sii=name, entrada=SII_URL[year])
    return candidates, {"filas": rows, "sin_correspondencia": unmapped,
                        "sha256_pdf": hashlib.sha256(Path(path).read_bytes()).hexdigest()}

def domain(url):
    host = urllib.parse.urlsplit(url).hostname or ""
    parts = host.lower().split(".")
    suffixes = {"gob.cl", "gov.cl", "com.cl", "org.cl", "co.cl", "net.cl",
                "blogspot.com", "wordpress.com", "wixsite.com"}
    size = 3 if ".".join(parts[-2:]) in suffixes else 2
    return ".".join(parts[-size:])

def named_host(host):
    return bool(re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z][a-z0-9-]+", host or ""))

def public_reference(url):
    parts = urllib.parse.urlsplit(url)
    try:
        if not named_host(parts.hostname) or parts.username or parts.password:
            return False
    except ValueError:
        return False
    decoded = urllib.parse.unquote(url)
    if "@" in decoded or re.search(r"(?<!\d)\d{1,2}\.?\d{3}\.?\d{3}[-‐–][0-9kK](?![a-zA-Z0-9])", decoded):
        return False
    sensitive_keys = {"rut", "run", "ruc", "dv", "dni", "cedula", "idpersona", "nombre",
                      "apellido", "email", "mail", "correo", "telefono", "celular", "token", "password"}
    return not any(normalize(key).replace(" ", "") in sensitive_keys
                   for key, value in urllib.parse.parse_qsl(parts.query))

def family_destination(base, family, url):
    if not public_reference(url):
        return False
    target = urllib.parse.urlsplit(url)
    group = domain(url)
    if group in SOCIAL or (group != domain(base) and group not in CROSS_DOMAIN):
        return False
    path = target.path.lower()
    if "/banners/click/" in path or (family, path) in DISCARDED_LINKS:
        return False
    if group == "portaltransparencia.cl" and family != "transparencia" and "/-/ta/" not in path:
        return False
    return True

def safe_url(url):
    try:
        parsed = urllib.parse.urlsplit(url)
        if parsed.scheme != "https" or parsed.username or parsed.password or parsed.port not in (None, 443):
            return False
        return public_reference(url)
    except ValueError:
        return False

def check_public(host):
    addresses = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    if not addresses or any(not ipaddress.ip_address(item[4][0]).is_global for item in addresses):
        raise ValueError("DNS no público")

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class Page(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.labels = []
        self.page_titles = []
        self.text = []
        self.links = []
        self.current = None
        self.highlight = None
        self.hidden = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ("script", "style", "template"):
            self.hidden = tag
        if self.hidden:
            return
        if tag in ("title", "h1"):
            self.highlight = tag
        if tag == "meta" and (attrs.get("property") or attrs.get("name")) in ("og:site_name", "og:title", "application-name"):
            self.labels.append(attrs.get("content") or "")
        if tag == "img" and (attrs.get("alt") or "").strip():
            self.labels.append(attrs["alt"])
        if tag == "a" and attrs.get("href"):
            self.current = (attrs["href"], [attrs.get("aria-label") or attrs.get("title") or ""])
        if tag == "img" and self.current:
            self.current[1].append(attrs.get("alt") or "")

    def handle_endtag(self, tag):
        if tag == self.hidden:
            self.hidden = None
        if tag == self.highlight:
            self.highlight = None
        if tag == "a" and self.current:
            url, parts = self.current
            self.links.append((url, " ".join(parts).strip()))
            self.current = None

    def handle_data(self, data):
        if self.hidden or not data.strip():
            return
        self.text.append(data)
        if self.highlight:
            self.labels.append(data)
        if self.highlight == "title":
            self.page_titles.append(data)
        if self.current:
            self.current[1].append(data)

def robots_allows(parser, url):
    for entry in parser.entries:
        if entry.applies_to(AGENT):
            break
    else:
        entry = parser.default_entry
    if entry is None:
        return True
    parts = urllib.parse.urlsplit(url)
    target = urllib.parse.urlunsplit(("", "", parts.path or "/", parts.query, ""))
    target = urllib.parse.unquote(target)
    matches = []
    for rule in entry.rulelines:
        value = urllib.parse.unquote(rule.path)
        terminator = "$" if value.endswith("$") else ""
        value = value[:-1] if terminator else value
        expression = re.escape(value).replace(r"\*", ".*") + terminator
        if re.match(expression, target):
            matches.append((len(value.replace("*", "")), rule.allowance))
    return max(matches, default=(0, True))[1]

def is_blocked_page(html, page):
    labels = normalize(" ".join(page.labels))
    return bool(re.search(r"\b(just a moment|access denied|request blocked|attention required|"
                          r"verifica que eres humano|robot check|captcha challenge|checking your browser)\b", labels)
                or re.search(r"(?i)(/cdn-cgi/challenge-platform/|id=[\"']challenge-form)", html))

def identity(page, commune):
    name = normalize(commune)
    names = sorted({name, *NAME_ALIASES.get(name, ())}, key=len, reverse=True)
    labels = normalize(" ".join(page.labels))
    body = normalize(" ".join(page.text))
    authority = r"(?:municipalidad(?: (?:de la|de|del))?|municipio(?: de)?)"
    controls = {
        "concejo": r"\bconcejo municipal\b",
        "transparencia": r"\btransparencia (?:activa|municipal)\b",
        "tramites": r"\b(?:tramites|servicios municipales|permiso de circulacion)\b",
        "alcaldia": r"\balcaldia\b",
        "direcciones": r"\b(?:direccion|departamentos) (?:de |del )?(?:obras|municipales)\b",
        "cuenta": r"\bcuentas? publicas?\b",
        "ordenanzas": r"\bordenanzas municipales\b",
    }
    signals = [key for key, pattern in controls.items() if re.search(pattern, body)]
    if re.search(r"\b(domain for sale|buy this domain|sedo domain parking|dominio en venta|"
                 r"this domain is parked|dan com domain park|pagina de parking)\b", body):
        return "sitio reciclado o aparcado", "", []
    if re.search(r"\b(chubut|argentina|municipalidad distrital|municipalidad provincial)\b", normalize(" ".join(page.page_titles))):
        return "homónimo no chileno", "", []
    for place in names:
        full = rf"\b{authority} {re.escape(place)}\b"
        if re.search(full, labels) and len(signals) >= 2:
            return "verificada", f"identidad municipal explícita en title/og/h1/alt ({place})", signals
        if re.search(full, body) and re.search(rf"\b{re.escape(place)}\b", labels) and len(signals) >= 3:
            return "verificada", f"identidad municipal en contenido y topónimo en title/og/h1/alt ({place})", signals
    return "identidad no comprobada", "", signals

def family_links(page, base):
    found = {}
    for href, text in page.links:
        label = normalize(text)
        if not label or len(label) > 105 or len(label.split()) > 12:
            continue
        if re.search(r"\b(solicitud|solicitar|derecho de acceso|participacion|noticia)\b", label):
            continue
        url = urllib.parse.urljoin(base, href.strip())
        parsed = urllib.parse.urlsplit(url)
        if not named_host(parsed.hostname) or parsed.username or parsed.password or parsed.scheme not in ("http", "https"):
            continue
        if parsed.path in ("", "/") and not parsed.query and (domain(url) == domain(base) or parsed.hostname in ("www.facebook.com", "www.instagram.com")):
            continue
        if urllib.parse.urlsplit(base)._replace(fragment="").geturl() == parsed._replace(fragment="").geturl():
            continue
        if parsed.hostname in ("datos.gob.cl", "www.datos.gob.cl") and "transparencia" in label:
            continue
        # Solo se conserva un vínculo por familia; no se guarda el texto libre.
        safe_query = [(key, value) for key, value in urllib.parse.parse_qsl(parsed.query)
                      if re.fullmatch(r"(?:id|p|page_id|org|organismo|codOrganismo|idOrganismo|"
                                      r"codigo|idEntidad|idEnlace|modulo|entidad|me|anio|year)", key, re.I)
                      and re.fullmatch(r"[a-zA-Z0-9_-]{1,24}", value)]
        if parsed.query and len(safe_query) != len(urllib.parse.parse_qsl(parsed.query)):
            continue
        if re.search(r"(?:\.(?:pdf|xlsx?|docx?|zip)$|@|(?:/\d{4}/\d\d/)|/(?:noticia|news|blog)/)", parsed.path, re.I):
            continue
        url = parsed._replace(query=urllib.parse.urlencode(safe_query), fragment="").geturl()
        for family, pattern in FAMILIES.items():
            if not re.search(pattern, label):
                continue
            if not family_destination(base, family, url):
                continue
            if family == "actos" and label in ("acta", "actas"):
                continue
            if family == "presupuesto" and "ejecucion" in label:
                continue
            score = (int(len(label.split()) <= 5), int(domain(url) == domain(base)))
            if family not in found or score > found[family][0]:
                found[family] = (score, url)
    return {family: value[1] for family, value in sorted(found.items())}

class Auditor:
    def __init__(self):
        self.robots = {}
        self.stop = {}
        self.locks = {}
        self.guard = threading.Lock()
        self.last = {}

    def pace(self, group, seconds=1.0):
        time.sleep(max(0, self.last.get(group, 0) + seconds - time.monotonic()))
        self.last[group] = time.monotonic()

    def request(self, url, cap, group, delay=1.0):
        host = urllib.parse.urlsplit(url).hostname
        self.pace(group, delay)
        check_public(host)
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
        request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept-Encoding": "identity"})
        try:
            response = opener.open(request, timeout=6)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            code = response.code
            headers = response.headers
            if code != 200:
                return code, headers, b"", ""
            size = headers.get("Content-Length", "")
            if size.isdigit() and int(size) > cap:
                return code, headers, b"", "límite de tamaño"
            data = response.read(cap + 1)
            if len(data) > cap:
                return code, headers, b"", "límite de tamaño"
            return code, headers, data, ""

    def robots_for(self, origin, group, events):
        if origin in self.robots:
            return self.robots[origin]
        url = origin + "/robots.txt"
        for hop in range(3):
            code, headers, payload, reason = self.request(url, 128 * 1024, group)
            events.append({"robots": url, "http": code})
            if code in (301, 302, 303, 307, 308):
                target = urllib.parse.urljoin(url, headers.get("Location", ""))
                if not safe_url(target) or domain(target) != group:
                    return None, "redirección robots fuera de dominio HTTPS"
                url = target
                continue
            if code in (401, 403, 429, 451):
                self.stop[group] = f"robots HTTP {code}"
                return None, self.stop[group]
            if code in (404, 410):
                parser = urllib.robotparser.RobotFileParser()
                parser.allow_all = True
                self.robots[origin] = (parser, "")
                return parser, ""
            if code != 200 or reason:
                return None, reason or f"robots HTTP {code}"
            value = payload.decode("utf-8-sig", "replace")
            if is_blocked_page(value, Page(value)):
                self.stop[group] = "desafío en robots"
                return None, self.stop[group]
            if "<html" in value.lower() or "<!doctype" in value.lower():
                return None, "robots respondió HTML"
            parser = urllib.robotparser.RobotFileParser()
            parser.parse(value.splitlines())
            self.robots[origin] = (parser, "")
            return parser, ""
        return None, "límite de redirecciones robots"

    def get(self, url, cap=1200 * 1024, expected=("html",)):
        events = []
        if not safe_url(url):
            return url, [], None, "entrada no HTTPS o no válida"
        group = domain(url)
        if group in BLOCKED:
            return url, [], None, "destino restringido en tanda previa"
        with self.guard:
            lock = self.locks.setdefault(group, threading.Lock())
        with lock:
            try:
                for hop in range(4):
                    if group in self.stop:
                        return url, events, None, self.stop[group]
                    parts = urllib.parse.urlsplit(url)
                    robots, reason = self.robots_for(f"{parts.scheme}://{parts.netloc}", group, events)
                    if reason:
                        return url, events, None, reason
                    if not robots_allows(robots, url):
                        self.stop[group] = "robots excluye recurso"
                        return url, events, None, self.stop[group]
                    delay = max(1, robots.crawl_delay(AGENT) or 0, robots.crawl_delay("*") or 0)
                    rate = robots.request_rate(AGENT) or robots.request_rate("*")
                    if rate:
                        delay = max(delay, rate.seconds / rate.requests)
                    if delay > 10:
                        return url, events, None, "pausa robots superior al límite operativo"
                    code, headers, body, reason = self.request(url, cap, group, delay)
                    events.append({"recurso": url, "http": code})
                    if code in (301, 302, 303, 307, 308):
                        target = urllib.parse.urljoin(url, headers.get("Location", ""))
                        if not safe_url(target) or domain(target) != group:
                            return url, events, None, "redirección fuera de dominio HTTPS"
                        url = target
                        continue
                    if code in (401, 403, 429, 451, 503):
                        self.stop[group] = f"HTTP {code}"
                        return url, events, None, self.stop[group]
                    if code != 200 or reason:
                        return url, events, None, reason or f"HTTP {code}"
                    content_type = headers.get_content_type()
                    if content_type == "text/html":
                        html = body.decode(headers.get_content_charset() or "utf-8", "replace")
                        parsed = Page(html)
                        if re.search(r"\b(?:se prohibe|queda prohibid[oa]) (?:el )?(?:scraping|rastreo|"
                                     r"acceso automatizado|extraccion automatizada)\b", normalize(" ".join(parsed.text))):
                            self.stop[group] = "términos excluyen consulta automatizada"
                            return url, events, None, self.stop[group]
                        if is_blocked_page(html, parsed):
                            self.stop[group] = "desafío de acceso"
                            return url, events, None, self.stop[group]
                        if "html" in expected:
                            return url, events, parsed, ""
                    elif "pdf" in expected and body.startswith(b"%PDF-"):
                        return url, events, body, ""
                    return url, events, None, f"tipo no previsto ({content_type})"
            except (urllib.error.URLError, OSError, ValueError, LookupError) as error:
                cause = getattr(error, "reason", error)
                message = "DNS no público" if str(cause) == "DNS no público" else type(cause).__name__
                return url, events, None, message
            return url, events, None, "límite de redirecciones"

    def homepage(self, row, candidate):
        final, events, page, reason = self.get(candidate["url"])
        result = {**candidate, "url_final": final if events else "", "consultas": events}
        if reason:
            restricted = re.search(r"401|403|429|451|desafío|excluye|restringido|pausa robots", reason)
            failed = re.fullmatch(r"(?:robots )?HTTP (?:404|410|5\d\d)|gaierror", reason)
            result.update(estado="restringida" if restricted else "caída" if failed else "descubierta", detalle=reason)
            return result
        state, marker, signals = identity(page, row["comuna"])
        result.update(estado="verificada" if state == "verificada" else "descubierta", detalle=state,
                      identidad=marker, indicios=signals)
        if state == "verificada":
            result["enlaces"] = family_links(page, final)
            result["huella"] = digest({key: result[key] for key in ("url_final", "identidad", "indicios", "enlaces")})
        return result

def write_json(path, value):
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(path)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sii-2024", type=Path, required=True)
    parser.add_argument("--sii-2025", type=Path, required=True)
    parser.add_argument("--salida", type=Path, required=True, help="Caché JSON de proyecciones")
    parser.add_argument("--extras", type=Path)
    parser.add_argument("--revisar-identidad", action="store_true",
                        help="Reconsulta solo diagnósticos de identidad corregibles")
    parser.add_argument("--cut", action="append", help="Acota la consulta a uno o varios CUT")
    parser.add_argument("--trabajadores", type=int, choices=range(1, 13), default=8)
    args = parser.parse_args()
    municipalities = padron(HERE.parent / "padrones/padron.csv")
    old, old_info = calendar(args.sii_2024, 2024, municipalities)
    new, new_info = calendar(args.sii_2025, 2025, municipalities)
    extras = json.loads(args.extras.read_text(encoding="utf-8")) if args.extras else {}
    cache = json.loads(args.salida.read_text(encoding="utf-8")) if args.salida.exists() else {}
    output = {"sii": {"2024": old_info, "2025": new_info}, "municipios": cache.get("municipios", {})}
    auditor = Auditor()
    for entry in output["municipios"].values():
        for check in entry.get("pruebas", []):
            if check["estado"] == "restringida" and check.get("url"):
                auditor.stop[domain(check["url"])] = check["detalle"]

    def process(row):
        cut = row["cut"]
        historical = [source[cut] for source in (new, old) if cut in source]
        trials = list(output["municipios"].get(cut, {}).get("pruebas", []))
        seen = {check["url"] for check in trials
                if not args.revisar_identidad or check["detalle"] != "homónimo no chileno"}
        candidates = historical + extras.get(cut, [])
        if any(check["estado"] == "verificada" for check in trials):
            return cut, dict(historico=historical, pruebas=trials)
        for entry in candidates:
            if not entry["url"] or entry["url"] in seen:
                continue
            if domain(entry["url"]) in {domain(check["url"]) for check in trials if check.get("detalle") == "sitio reciclado o aparcado"}:
                continue
            seen.add(entry["url"])
            check = auditor.homepage(row, entry)
            trials.append(check)
            if check["estado"] == "verificada":
                break
        return cut, dict(historico=historical, pruebas=trials)

    selected = [row for row in municipalities if not args.cut or row["cut"] in args.cut]
    with ThreadPoolExecutor(max_workers=args.trabajadores) as pool:
        for cut, result in pool.map(process, selected):
            output["municipios"][cut] = result
            write_json(args.salida, output)
    print(f'{len(output["municipios"])} CUT municipales en caché')

if __name__ == "__main__":
    main()
