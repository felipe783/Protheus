# Estrutura do Projeto

```text
Protheus/
	📁 FrontEnd
	|  |--index.html
	|  |--script.js
	|  |--style.css
	📁 api
	|  |--📁 routers
	|  |  |--ControllerDocument.py
	|  |--__init__.py
	|  |--main.py
	📁 application
	|  |--📁 input
	|  |  |--DocumentInput.py
	|  |--📁 output
	|  |  |--DocumentOutput.py
	|  |--DocumentExtensionDetector.py
	|  |--DocumentExtractor.py
	|  |--DocumentTypeDetector.py
	|  |--ExtractDocumentUseCase.py
	📁 core
	|  |--📁 Logs
	|  |  |--LogUploadConfig.py
	|  |--DocumentKeyWords.py
	|  |--DocumentPatternsRegex.py
	|  |--dbPathConfig.py
	📁 domain
	|  |--📁 interfaces
	|  |  |--DocumentExtractor.py
	|  |  |--DocumentRepository.py
	|  |  |--FileReader.py
	|  |  |--FileReaderFactory.py  ← contrato
	|  |--📁 models
	|     |--Document.py
	|     |--DocumentExtension.py
	|     |--DocumentType.py
	|     |--DocumentUUID.py
	📁 infrastructure
	|  |--📁 db
	|  |  |--db.json      ← criado pela API, fora do Git
	|  |--📁 logs
	|  |  |--uploads_logs.log
	|  |--📁 persistence
	|  |  |--📁 entity
	|  |  |  |--DocumentEntity.py
	|  |  |--📁 repository
	|  |     |--JsonDocumentRepository.py
	|  |     |--JsonRepositoryDeps.py
	|  |--📁 readers
	|     |--FileReaderFactory.py  ← implementação
	|     |--DocxReader.py
	|     |--OdtReader.py
	|     |--PdfReader.py
	|     |--XmlReader.py
	|     |--ZipXml.py  ← confere DOCX/ODT antes de abrir
	📁 docs              ← documentação de arquitetura (.md)
	📁 test
	|  |--test_api.py
	|  |--test_db.py
	|  |--test_detector_extractor.py
	|  |--test_log.py
	|  |--test_readers.py
	|  |--test_use_case.py
	📁 vault             ← esta documentação (Obsidian); índice em _Protheus
	|--requirements.txt  ← dependências
	|--test.xml / test2.pdf / test3.odt  ← arquivos de exemplo
```
## Pastas

- `api/`: entrada HTTP. Ver [[Main (Protheus)|Main]].
- `routers/`: rotas da API, Ver [[!Modulo API (Protheus)|!Modulo API]]
- `application/`: casos de uso, detectores e extrator. Ver [[!Modulo Application (Protheus)|!Modulo Application]].
- `core/`: configuracoes e constantes transversais. Ver [[!Modulo Core (Protheus)|!Modulo Core]].
- `domain/`: modelos e interfaces. Ver [[!Modulo Domain (Protheus)|!Modulo Domain]].
- `infrastructure/`: implementacoes tecnicas. Ver [[!Modulo Infraestrutura (Protheus)|!Modulo Infraestrutura]].

