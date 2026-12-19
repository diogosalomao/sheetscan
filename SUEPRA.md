# SUEPRA

Adaptação PT-BR do [Sheetscan](https://github.com/dsalex1/sheetscan). O reconhecimento musical homr, o editor e a geração de MusicXML/MIDI seguem o fluxo original.

## Desenvolvimento

Em `web/`: `npm ci`, disponibilize `public/homr.zip` e `public/models/{decoder,encoder,segnet}.onnx` (mesmos arquivos do build de referência; consulte o README e as licenças dos modelos), depois execute `npm run dev`. A primeira leitura baixa os modelos. Os timbres são sintetizados localmente; a seleção afeta a escuta, não o MIDI exportado.

## Build estático

`npm run build` gera `web/dist/`. Por padrão, o motor depende dos runtimes do Pyodide e do ONNX Runtime em CDN. Para empacotar a leitura **sem CDN em tempo de uso**:

```sh
python3 tools/pack_runtime.py
VITE_SUEPRA_SELF_HOSTED=1 npm run build
```

O empacotamento baixa as wheels em tempo de build e verifica as somas do lockfile. No modo autônomo, texto embutido em PDFs continua disponível, mas o OCR auxiliar para letras/títulos em imagens não é iniciado. O motor OMR de notas permanece ativo. Preserve os avisos e licenças ao distribuir código e modelos.

Sirva a pasta `dist/` em HTTPS (ou localhost para testes); em Safari sem JSPI, envie COOP `same-origin` e COEP `require-corp`. Teste a URL final: confirme o reconhecimento, reprodução e exportação em Chromium, WebKit e num iPhone físico com PDF e foto. Nada neste build publica arquivos automaticamente.
