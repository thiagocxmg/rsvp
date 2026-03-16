from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import fitz  # PyMuPDF

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def limpar_texto(texto):
    texto_limpo = texto.replace('\n', ' ')
    while '  ' in texto_limpo:
        texto_limpo = texto_limpo.replace('  ', ' ')
    return texto_limpo.strip()

@app.post("/extrair-pdf/")
async def extrair_pdf(arquivo: UploadFile = File(...)):
    conteudo = await arquivo.read()
    documento = fitz.open(stream=conteudo, filetype="pdf")
    
    # Passo 1: Descobrir o tamanho da fonte principal do documento
    tamanhos_fonte = {}
    for num_pagina in range(len(documento)):
        pagina = documento.load_page(num_pagina)
        dicionario = pagina.get_text("dict")
        for bloco in dicionario.get("blocks", []):
            if bloco.get("type") == 0:  # Verifica se é um bloco de texto
                for linha in bloco.get("lines", []):
                    for span in linha.get("spans", []):
                        tamanho = round(span.get("size"))
                        # Soma a quantidade de caracteres que usam essa fonte
                        tamanhos_fonte[tamanho] = tamanhos_fonte.get(tamanho, 0) + len(span.get("text"))
                        
    # A fonte com mais caracteres é o nosso "corpo de texto" padrão
    fonte_base = max(tamanhos_fonte, key=tamanhos_fonte.get) if tamanhos_fonte else 12
    
    # Passo 2: Extrair os blocos e classificar como 'titulo' ou 'paragrafo'
    conteudo_estruturado = []
    
    for num_pagina in range(len(documento)):
        pagina = documento.load_page(num_pagina)
        dicionario = pagina.get_text("dict")
        
        for bloco in dicionario.get("blocks", []):
            if bloco.get("type") == 0:
                texto_bloco = ""
                eh_titulo = False
                
                for linha in bloco.get("lines", []):
                    for span in linha.get("spans", []):
                        texto_bloco += span.get("text", "") + " "
                        # Se a fonte do trecho for visivelmente maior que a base, é título
                        if round(span.get("size")) > fonte_base + 1:
                            eh_titulo = True
                            
                texto_pronto = limpar_texto(texto_bloco)
                
                # Só adiciona se o bloco tiver conteúdo real
                if len(texto_pronto) > 3: 
                    conteudo_estruturado.append({
                        "tipo": "titulo" if eh_titulo else "paragrafo",
                        "texto": texto_pronto
                    })
                    
    return {"blocos": conteudo_estruturado}