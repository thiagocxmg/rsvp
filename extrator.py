import fitz  # É assim que importamos o PyMuPDF

def extrair_texto_pdf(caminho_arquivo):
    texto_completo = ""
    # Abre o documento PDF
    documento = fitz.open(caminho_arquivo)
    
    # Percorre todas as páginas do arquivo
    for num_pagina in range(len(documento)):
        pagina = documento.load_page(num_pagina)
        # Extrai o texto da página atual
        texto_pagina = pagina.get_text()
        texto_completo += texto_pagina + " "
        
    return texto_completo

def limpar_texto(texto):
    # Remove quebras de linha indesejadas que quebram frases no meio
    # Isso é crucial para o RSVP não pausar no meio de uma frase
    texto_limpo = texto.replace('\n', ' ')
    
    # Substitui espaços duplos por espaços simples
    while '  ' in texto_limpo:
        texto_limpo = texto_limpo.replace('  ', ' ')
        
    return texto_limpo.strip()

# Execução do script
if __name__ == "__main__":
    # Substitua pelo nome de um PDF que você tenha na mesma pasta
    arquivo_pdf = "procuracao.pdf" 
    
    try:
        print("Lendo o PDF...")
        texto_bruto = extrair_texto_pdf(arquivo_pdf)
        texto_pronto = limpar_texto(texto_bruto)
        
        # Salva o resultado em um arquivo de texto
        with open("texto_extraido.txt", "w", encoding="utf-8") as arquivo_saida:
            arquivo_saida.write(texto_pronto)
            
        print("Extração concluída! O texto foi salvo em 'texto_extraido.txt'.")
        
    except FileNotFoundError:
        print(f"Erro: O arquivo '{arquivo_pdf}' não foi encontrado.")
    except Exception as e:
        print(f"Ocorreu um erro inesperado: {e}")