from django.http import JsonResponse
from django.shortcuts import render
from django.templatetags.static import static
from .models import ConfiguracaoBiblioteca


def manifest(request):
    cfg = ConfiguracaoBiblioteca.carregar()
    dados = {
        "name": cfg.nome,
        "short_name": cfg.nome[:12],
        "description": cfg.mensagem_boas_vindas,
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": cfg.cor_fundo,
        "theme_color": cfg.cor_primaria,
        "icons": [
            {"src": static("core/icons/icon-192.png"), "sizes": "192x192", "type": "image/png"},
            {"src": static("core/icons/icon-512.png"), "sizes": "512x512", "type": "image/png"},
        ],
    }
    return JsonResponse(dados, content_type="application/manifest+json")


def service_worker(request):
    resp = render(request, "core/sw.js", content_type="application/javascript")
    resp["Cache-Control"] = "no-cache"
    return resp


def offline(request):
    return render(request, "core/offline.html")
