import os
import re
import csv
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

BASE = "https://www.camara.leg.br"
LISTA_URLS = [
    "https://www.camara.leg.br/deputados/quem-sao/resultado?search=&partido=&uf=PE&legislatura=57&sexo=&pagina=1",
    "https://www.camara.leg.br/deputados/quem-sao/resultado?search=&partido=&uf=PE&legislatura=57&sexo=&pagina=2",
]
PASTA_DESTINO = "fotos_camara_pe"
CSV_SAIDA = "fotos_camara_pe_urls.csv"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0 Safari/537.36"
}

session = requests.Session()
session.headers.update(HEADERS)

os.makedirs(PASTA_DESTINO, exist_ok=True)

def limpar_nome(nome):
    nome = nome.strip().lower()
    nome = re.sub(r"[^\w\s-]", "", nome, flags=re.UNICODE)
    nome = re.sub(r"[\s_-]+", "-", nome)
    return nome.strip("-")

def obter_html(url):
    r = session.get(url, timeout=30)
    r.raise_for_status()
    return r.text

def extrair_links_deputados(html):
    soup = BeautifulSoup(html, "html.parser")
    links = set()

    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        full = urljoin(BASE, href)

        if re.search(r"^https://www\.camara\.leg\.br/deputados/\d+/?$", full):
            links.add(full.rstrip("/"))

    return sorted(links)

def extrair_nome_pagina(html):
    soup = BeautifulSoup(html, "html.parser")

    candidatos = []
    for seletor in ["h1", ".titulo", ".title", ".nome-deputado"]:
        for el in soup.select(seletor):
            txt = el.get_text(" ", strip=True)
            if txt:
                candidatos.append(txt)

    for nome in candidatos:
        nome_limpo = re.sub(r"\s+", " ", nome).strip()
        if len(nome_limpo) > 3:
            return nome_limpo

    return None

def extrair_imagens_relevantes(html, page_url):
    soup = BeautifulSoup(html, "html.parser")
    imgs = []

    for img in soup.find_all("img"):
        src = img.get("src") or img.get("data-src") or img.get("srcset")
        if not src:
            continue

        if "," in src and " " in src:
            src = src.split(",")[0].strip().split(" ")[0]

        img_url = urljoin(page_url, src)

        if "camara.leg.br" not in img_url:
            continue

        alt = (img.get("alt") or "").strip()
        cls = " ".join(img.get("class", []))
        imgs.append({
            "img_url": img_url,
            "alt": alt,
            "class": cls
        })

    seen = set()
    unicos = []
    for item in imgs:
        if item["img_url"] not in seen:
            seen.add(item["img_url"])
            unicos.append(item)

    return unicos

def escolher_foto_principal(imagens, nome_slug="", nome_real=""):
    if not imagens:
        return None

    prioridades = []

    nome_slug = (nome_slug or "").lower()
    nome_real = (nome_real or "").lower()

    for item in imagens:
        url = item["img_url"].lower()
        alt = item["alt"].lower()
        cls = item["class"].lower()

        score = 0

        if "/deputados/" in url:
            score += 2
        if any(x in url for x in ["foto", "fotodeputado", "deputado", "parlamentar", "perfil"]):
            score += 5
        if any(x in cls for x in ["img", "foto", "deputado", "perfil"]):
            score += 3
        if nome_slug and nome_slug in url:
            score += 5
        if nome_real and nome_real in alt:
            score += 6
        if any(x in url for x in ["logo", "icone", "icon", "marca", "banner"]):
            score -= 5
        if any(x in alt for x in ["logo", "camara", "brasao"]):
            score -= 3

        prioridades.append((score, item))

    prioridades.sort(key=lambda x: x[0], reverse=True)
    melhor = prioridades[0][1]

    if prioridades[0][0] < 1:
        return None

    return melhor

def extensao_da_url(url, content_type=None):
    path = urlparse(url).path
    ext = os.path.splitext(path)[1].lower()

    if ext in [".jpg", ".jpeg", ".png", ".webp"]:
        return ext

    if content_type:
        ct = content_type.lower()
        if "jpeg" in ct or "jpg" in ct:
            return ".jpg"
        if "png" in ct:
            return ".png"
        if "webp" in ct:
            return ".webp"

    return ".jpg"

def baixar_imagem(url, destino):
    r = session.get(url, stream=True, timeout=60)
    r.raise_for_status()

    with open(destino, "wb") as f:
        for chunk in r.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)

    return r.headers.get("Content-Type", "")

def main():
    todos_links = set()

    for lista_url in LISTA_URLS:
        print(f"Acessando lista: {lista_url}")
        html_lista = obter_html(lista_url)
        links = extrair_links_deputados(html_lista)
        print(f"{len(links)} perfis encontrados nesta página.")
        todos_links.update(links)
        time.sleep(0.5)

    links = sorted(todos_links)
    print(f"\nTotal de perfis únicos encontrados: {len(links)}")

    registros = []

    for i, link in enumerate(links, start=1):
        try:
            print(f"[{i}/{len(links)}] Processando {link}")
            html = obter_html(link)

            nome_real = extrair_nome_pagina(html) or ""
            slug_nome = limpar_nome(nome_real) if nome_real else link.rstrip("/").split("/")[-1]

            imagens = extrair_imagens_relevantes(html, link)
            foto = escolher_foto_principal(imagens, nome_slug=slug_nome, nome_real=nome_real)

            if not foto:
                print("  Nenhuma foto principal encontrada.")
                continue

            img_url = foto["img_url"]

            tmp_resp = session.get(img_url, stream=True, timeout=30)
            tmp_resp.raise_for_status()
            ext = extensao_da_url(img_url, tmp_resp.headers.get("Content-Type", ""))

            nome_arquivo = f"{slug_nome}{ext}"
            destino = os.path.join(PASTA_DESTINO, nome_arquivo)

            with open(destino, "wb") as f:
                for chunk in tmp_resp.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            registros.append({
                "nome": nome_real,
                "slug": slug_nome,
                "pagina_deputado": link,
                "url_foto": img_url,
                "arquivo_local": destino
            })

            print(f"  OK -> {destino}")
            time.sleep(0.5)

        except Exception as e:
            print(f"  Erro em {link}: {e}")

    with open(CSV_SAIDA, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["nome", "slug", "pagina_deputado", "url_foto", "arquivo_local"]
        )
        writer.writeheader()
        writer.writerows(registros)

    print("\nConcluído.")
    print(f"Fotos salvas em: {PASTA_DESTINO}")
    print(f"CSV salvo em: {CSV_SAIDA}")
    print(f"Total baixado: {len(registros)}")

if __name__ == "__main__":
    main()