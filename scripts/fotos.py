"""Robot de fotos de Caja y Ventas (Vibras Positivas HM).

Baja fotos reales (Unsplash; si falla, Wikimedia Commons) para el encabezado
de la app y para los productos de ejemplo, y arma la imagen de vista previa
(la que sale al compartir el enlace) con la URL de Netlify.
Si una foto no se puede bajar, deja la que ya estaba.
"""
import io
import json
import os
import urllib.error
import urllib.parse
import time
import urllib.request

# Palabras que delatan fotos que no sirven (recortes de periódico, mapas, dibujos…)
MALAS = ["newspaper", "poster", "advert", "logo", "map", "drawing", "diagram", "svg", "chart",
         "black power", "rawon", "bumbu", "station", "bathroom", "processing", "label", "museum", "1969", "1912", "homes and gardens", "manufacturers", "campbell", "soup", "engraving", "illustration", "catalog", "grocer", "1908", "empty", "covid", "pandemic", "shortage", "arroyo", "pan de az", "mountain", "river", "cerro"]

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(RAIZ, "img")
os.makedirs(IMG, exist_ok=True)
UA = {"User-Agent": "CajaYVentas/1.0 (Vibras Positivas HM; github.com/haroldco45/caja-y-ventas)"}
URL_APP = "caja-y-ventas.netlify.app"

# Encabezado: tienda de barrio / mostrador / estanterías
HERO = {
    "unsplash": [
        "photo-1542838132-92c53300491e",
        "photo-1604719312566-8912e9227c6a",
        "photo-1578916171728-46686eac8d58",
        "photo-1534723452862-4c874018d66d",
    ],
    "commons": ["tienda de barrio Colombia", "corner shop shelves", "grocery store shelves"],
}

# Productos de ejemplo (el nombre del archivo es img/p-<clave>.jpg)
PRODUCTOS = {
    "arroz": ["white rice grains", "rice bag"],
    "huevos": ["chicken eggs carton", "brown eggs"],
    "aceite": ["sunflower oil bottles supermarket", "vegetable oil bottles shelf", "cooking oil bottles"],
    "leche": ["milk bag", "milk bottle"],
    "pan": ["bread rolls bakery", "pan blandito"],
    "panela": ["panela Colombia", "panela"],
    "cafe": ["ground coffee", "coffee beans"],
    "azucar": ["sugar bowl with spoon", "bowl of sugar", "white sugar in a bowl", "sugar cubes"],
    "gaseosa": ["plastic soda bottles supermarket shelf", "PET bottles soft drinks shelf", "soft drinks shelf supermarket"],
    "papel": ["papel higiénico", "toilet paper roll on holder", "toilet paper roll"],
    "jabon": ["colorful soap bars", "handmade soap bars market", "soap bar dish"],
    "arepas": ["arepas Colombia", "arepa"],
    "lentejas": ["lentils", "dry lentils"],
    "atun": ["canned tuna", "tuna can"],
    "agua": ["bottled water", "water bottles"],
    "galletas": ["saltine crackers", "crackers biscuits plate", "biscuits plate"],
}


def bajar(url, timeout=25):
    for intento in range(3):
        try:
            time.sleep(1.5)
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and intento < 2:
                time.sleep(15 * (intento + 1))
                continue
            raise


def abrir(data, minimo=500):
    im = Image.open(io.BytesIO(data))
    im.load()
    im = im.convert("RGB")
    # Descarta grabados y fotos viejas en blanco y negro o sepia: deben tener color
    sat = im.resize((64, 64)).convert("HSV").split()[1]
    if sum(sat.getdata()) / 4096 < 55:
        raise ValueError("foto sin color")
    if im.width < minimo or im.height < minimo * 0.55:
        raise ValueError("foto pequeña")
    return im


def de_unsplash(ids, ancho):
    for i in ids:
        try:
            return abrir(bajar(f"https://images.unsplash.com/{i}?w={ancho}&q=80&auto=format&fit=crop")), f"Unsplash {i}"
        except Exception as e:  # noqa: BLE001
            print("  unsplash falló", i, e)
    return None, None


def de_commons(consultas, ancho, minimo):
    for q in consultas:
        try:
            api = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
                "action": "query", "format": "json", "generator": "search",
                "gsrsearch": f"filetype:bitmap {q}", "gsrnamespace": 6, "gsrlimit": 8,
                "prop": "imageinfo", "iiprop": "url", "iiurlwidth": ancho,
            })
            datos = json.loads(bajar(api))
            for p in (datos.get("query", {}).get("pages", {}) or {}).values():
                info = (p.get("imageinfo") or [{}])[0]
                url = info.get("thumburl") or info.get("url")
                titulo = p.get("title", "").lower()
                if not url or any(m in titulo for m in MALAS):
                    continue
                try:
                    return abrir(bajar(url), minimo), "Wikimedia Commons " + p.get("title", "")
                except Exception:  # noqa: BLE001
                    continue
        except Exception as e:  # noqa: BLE001
            print("  commons falló", q, e)
    return None, None


def recortar(im, w, h):
    r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = (im.width - w) // 2
    y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def fuente(tam, negrita=True):
    nombres = ["DejaVuSans-Bold.ttf" if negrita else "DejaVuSans.ttf"]
    for base in ["/usr/share/fonts/truetype/dejavu/", ""]:
        for n in nombres:
            try:
                return ImageFont.truetype(base + n, tam)
            except Exception:  # noqa: BLE001
                pass
    return ImageFont.load_default()


def vista_previa(foto):
    W, H = 1200, 630
    if foto is None:
        base = Image.new("RGB", (W, H), (11, 61, 46))
    else:
        base = recortar(foto, W, H).filter(ImageFilter.GaussianBlur(1))
    capa = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(capa)
    for x in range(W):
        a = int(235 - 150 * (x / W))
        d.line([(x, 0), (x, H)], fill=(8, 46, 35, max(a, 70)))
    base = Image.alpha_composite(base.convert("RGBA"), capa)
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([60, 70, 330, 118], 24, fill=(245, 166, 35, 255))
    d.text((84, 80), "TIENDA DIGITAL", font=fuente(26), fill=(30, 20, 0))
    d.text((60, 150), "Caja y Ventas", font=fuente(92), fill="white")
    d.text((60, 262), "Vende, controla el inventario", font=fuente(40, False), fill=(230, 245, 238))
    d.text((60, 312), "y cierra la caja desde el celular.", font=fuente(40, False), fill=(230, 245, 238))
    d.text((60, 372), "Gratis · Funciona sin internet · Español e inglés", font=fuente(28, False), fill=(200, 230, 218))
    d.rounded_rectangle([60, 470, 640, 540], 18, fill=(255, 255, 255, 255))
    d.text((84, 486), URL_APP, font=fuente(34), fill=(11, 61, 46))
    d.text((60, 570), "Vibras Positivas HM", font=fuente(26), fill=(245, 166, 35))
    return base.convert("RGB")


def main():
    creditos_p = os.path.join(IMG, "creditos.json")
    try:
        creditos = json.load(open(creditos_p, encoding="utf-8"))
    except Exception:  # noqa: BLE001
        creditos = {}

    print("Encabezado…")
    foto, fuente_f = de_unsplash(HERO["unsplash"], 1600)
    if foto is None:
        foto, fuente_f = de_commons(HERO["commons"], 1600, 900)
    if foto is not None:
        recortar(foto, 1600, 900).save(os.path.join(IMG, "hero.jpg"), "JPEG", quality=82, optimize=True)
        creditos["hero"] = fuente_f
    else:
        try:
            foto = Image.open(os.path.join(IMG, "hero.jpg")).convert("RGB")
        except Exception:  # noqa: BLE001
            foto = None
    vista_previa(foto).save(os.path.join(RAIZ, "og-caja.jpg"), "JPEG", quality=86, optimize=True)

    for clave, consultas in PRODUCTOS.items():
        if os.path.exists(os.path.join(IMG, f"p-{clave}.jpg")):
            continue  # ya tiene una buena; para cambiarla, borra el archivo
        print("Producto", clave)
        im, f = de_commons(consultas, 500, 300)
        if im is None:
            continue
        recortar(im, 400, 400).save(os.path.join(IMG, f"p-{clave}.jpg"), "JPEG", quality=78, optimize=True)
        creditos["p-" + clave] = f

    json.dump(creditos, open(creditos_p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("Listo")


if __name__ == "__main__":
    main()
