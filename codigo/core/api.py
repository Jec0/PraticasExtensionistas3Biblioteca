import json

from django.core.paginator import Paginator
from django.db.models import Avg, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET, require_POST

from .models import Autor, Categoria, InteracaoLivro, Livro


def _livro(l, detalhe=False):
    nota = getattr(l, "nota_media", None)
    d = {
        "id": l.pk,
        "titulo": l.titulo,
        "ano": l.ano,
        "autores": [a.nome for a in l.autores.all()],
        "categorias": [c.nome for c in l.categorias.all()],
        "capa": l.capa_src,
        "disponiveis": l.disponiveis,
        "nota_media": round(nota, 2) if nota else None,
    }
    if detalhe:
        d.update(sinopse=l.sinopse, isbn=l.isbn, editora=l.editora,
                 paginas=l.paginas, exemplares=l.exemplares)
    return d


def _livros_qs():
    return Livro.objects.prefetch_related("autores", "categorias").annotate(
        nota_media=Avg("interacoes__avaliacao"))


@require_GET
def livros(request):
    qs = _livros_qs()
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(titulo__icontains=q) | Q(autores__nome__icontains=q)
                       | Q(isbn__icontains=q)).distinct()
    cat = request.GET.get("categoria", "")
    if cat.isdigit():
        qs = qs.filter(categorias__id=cat)
    pag = Paginator(qs.order_by("titulo"), 24).get_page(request.GET.get("pagina"))
    return JsonResponse({
        "total": pag.paginator.count,
        "pagina": pag.number,
        "paginas": pag.paginator.num_pages,
        "resultados": [_livro(l) for l in pag.object_list],
    })


@require_GET
def livro_detalhe(request, pk):
    l = get_object_or_404(_livros_qs(), pk=pk)
    return JsonResponse(_livro(l, detalhe=True))


@require_GET
def categorias(request):
    return JsonResponse({"resultados": [{"id": c.pk, "nome": c.nome} for c in Categoria.objects.all()]})


@require_GET
def autores(request):
    return JsonResponse({"resultados": [{"id": a.pk, "nome": a.nome} for a in Autor.objects.all()]})


@require_POST
def avaliar(request, pk):
    if not request.user.is_authenticated:
        return JsonResponse({"erro": "Autenticação necessária."}, status=401)
    livro = get_object_or_404(Livro, pk=pk)
    try:
        corpo = json.loads(request.body or "{}")
        nota = int(corpo.get("nota"))
    except (ValueError, TypeError):
        return JsonResponse({"erro": "Informe 'nota' de 1 a 5."}, status=400)
    if not 1 <= nota <= 5:
        return JsonResponse({"erro": "A nota deve estar entre 1 e 5."}, status=400)
    inter, _ = InteracaoLivro.objects.get_or_create(usuario=request.user, livro=livro)
    inter.avaliacao = nota
    inter.resenha = str(corpo.get("resenha", "")).strip()
    inter.save()
    return JsonResponse({"livro": livro.pk, "nota": nota})
