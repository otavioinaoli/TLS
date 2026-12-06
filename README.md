# TLS — Comunicação segura com TLS 1.3

## Integrantes

- Letícia Ramos Fernandes
- Otávio Inácio de Oliveira

## 1. Criação dos certificados

### Instalação do OpenSSL

```bash
sudo apt install openssl
```

### Gerar chave privada da CA

```bash
openssl genrsa -out certificados/ca.key 4096
```

### Gerar certificado da CA

```bash
openssl req -x509 -new -nodes \
-key certificados/ca.key \
-sha256 -days 3650 \
-out certificados/ca.crt \
-subj "/CN=Leticia e Otavio" \
-addext "basicConstraints=critical,CA:TRUE" \
-addext "keyUsage=critical,keyCertSign,cRLSign"
```

### Criar chaves privadas e solicitações de certificados

**Servidor:**

```bash
openssl genrsa -out certificados/server.key 4096

openssl req -new \
-key certificados/server.key \
-out certificados/server.csr \
-subj "/CN=Servidor"
```

**Cliente:**

```bash
openssl genrsa -out certificados/client.key 4096

openssl req -new \
-key certificados/client.key \
-out certificados/client.csr \
-subj "/CN=Otavio"
```

### Definir extensões dos certificados

**Servidor:**

```bash
cat > certificados/server.ext <<'EOF'
basicConstraints=critical,CA:FALSE
keyUsage=critical,digitalSignature,keyEncipherment
extendedKeyUsage=serverAuth
subjectAltName=IP:192.168.18.37
EOF
```

**Cliente:**

```bash
cat > certificados/client.ext <<'EOF'
basicConstraints=critical,CA:FALSE
keyUsage=critical,digitalSignature,keyEncipherment
extendedKeyUsage=clientAuth
EOF
```

### Assinar os certificados com a CA

**Servidor:**

```bash
openssl x509 -req \
-in certificados/server.csr \
-CA certificados/ca.crt \
-CAkey certificados/ca.key \
-CAcreateserial \
-out certificados/server.crt \
-days 3650 -sha256 \
-extfile certificados/server.ext
```

**Cliente:**

```bash
openssl x509 -req \
-in certificados/client.csr \
-CA certificados/ca.crt \
-CAkey certificados/ca.key \
-CAserial certificados/ca.srl \
-out certificados/client.crt \
-days 3650 -sha256 \
-extfile certificados/client.ext
```

### Criar o arquivo client.pfx

O arquivo PFX contém o certificado e a chave privada do cliente, permitindo sua utilização no navegador.

```bash
openssl pkcs12 -export \
-out certificados/client.pfx \
-inkey certificados/client.key \
-in certificados/client.crt \
-certfile certificados/ca.crt \
-name "Cliente"
```

**Senha do keystore:** `1234`

---

## 2. Como executar o servidor TLS

### Pré-requisitos

- Python 3 instalado.
- Flask.
- Certificados digitais gerados e armazenados na pasta `certificados/`.

Para verificar a versão do Python:

```bash
python --version
```

### Criar e ativar o ambiente virtual

Na pasta raiz do projeto, crie o ambiente virtual (caso ainda não exista):

```bash
python -m venv venv
```

Ative o ambiente virtual no Linux/WSL:

```bash
source venv/bin/activate
```

### Instalar as dependências

Com o ambiente virtual ativado:

```bash
pip install flask
```

### Executar o servidor

Na pasta raiz do projeto, execute:

```bash
python main.py
```

O servidor será iniciado na porta `4433`, utilizando TLS 1.3.

Para encerrar o servidor, pressione `Ctrl + C`.

Para sair do ambiente virtual:

```bash
deactivate
```

---

## 3. Importação dos certificados no Windows

Para acessar o servidor pelo navegador, é necessário importar os certificados no Windows.

1. Digite `certmgr.msc` na barra de pesquisa do Windows.
2. Importe o arquivo `client.pfx` em **Pessoal → Certificados**.
3. Informe a senha do keystore: `1234`.
4. Importe o arquivo `ca.crt` em **Autoridades de Certificação Raiz Confiáveis → Certificados**.

## 4. Acessar o servidor

Com o servidor em execução, acesse pelo navegador:

```text
https://127.0.0.1:4433/
```

Para acessar pela rede local, utilize o IP da máquina que está executando o servidor:

```text
https://192.168.18.37:4433/
```