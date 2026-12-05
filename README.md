# TLS

## Como executar o servidor TLS


### 1. Pré-requisitos

* Python 3 e Flask instalado.
* Certificados digitais gerados e armazenados na pasta certificados/.

Na pasta raiz do projeto, crie o ambiente virtual (caso ainda não exista):

    python -m venv venv

E ative o ambiente (Linux):

    source venv/bin/activate

Instale a dependência:

    pip install flask

### 2. Executar o servidor

No terminal, acesse a pasta raiz do projeto e execute:

    python main.py

Para sair do ambiente virtual depois de utilizar o projeto:

    deactivate