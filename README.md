# TLS

## Criação dos certificados

### 1. Instalação do OpenSSL

    sudo apt install openssl

### 2. Gerar chave da CA

    openssl genrsa -out certificados/ca.key 4096

### 3. Gerar certificado da CA

    openssl req -x509 -new -nodes \
    -key certificados/ca.key \
    -sha256 -days 3650 \
    -out certificados/ca.crt \
    -subj "/CN=Letícia e Otávio" \
    -addext "basicConstraints=critical,CA:TRUE" \
    -addext "keyUsage=critical,keyCertSign,cRLSign"

### 4. Criar chaves privadas e certificaos do servidor e cliente

Servidor:

    openssl genrsa -out certificados/server.key 4096
    
    openssl req -new \
    -key certificados/server.key \
    -out certificados/server.csr \
    -subj "/CN=Servidor"

Cliente:

    openssl genrsa -out certificados/client.key 4096

    openssl req -new \
    -key certificados/client.key \
    -out certificados/client.csr \
    -subj "/CN=Otávio"

### 5. Definir extensões dos certificados

Servidor:

    cat > certificados/server.ext <<'EOF'
    basicConstraints=critical,CA:FALSE
    keyUsage=critical,digitalSignature,keyEncipherment
    extendedKeyUsage=serverAuth
    subjectAltName=IP:192.168.18.37
    EOF

Cliente:

    cat > certificados/client.ext <<'EOF'
    basicConstraints=critical,CA:FALSE
    keyUsage=critical,digitalSignature,keyEncipherment
    extendedKeyUsage=clientAuth
    EOF

### 6. Assinar os certificados

Servidor:

    openssl x509 -req \
    -in certificados/server.csr \
    -CA certificados/ca.crt \
    -CAkey certificados/ca.key \
    -CAcreateserial \
    -out certificados/server.crt \
    -days 3650 -sha256 \
    -extfile certificados/server.ext

Cliente:

    openssl x509 -req \
    -in certificados/client.csr \
    -CA certificados/ca.crt \
    -CAkey certificados/ca.key \
    -CAserial certificados/ca.srl \
    -out certificados/client.crt \
    -days 3650 -sha256 \
    -extfile certificados/client.ext

### 7. Criação do client.pfx para conseguir acessar o server pelo navegador

    openssl pkcs12 -export \
    -out certificados/client.pfx \
    -inkey certificados/client.key \
    -in certificados/client.crt \
    -certfile certificados/ca.crt \
    -name "Cliente"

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


### 3. Salvando certificados

digite certmgr.msc na barra de pesquisa do windows e importe o cliente.pfx na pasta pessoal/certificados e o arquivo ca.crt na pasta Autoridades de certificação confiáveis/certificados
